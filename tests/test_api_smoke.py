"""Basic API smoke tests for auth and feedback flows."""

from collections.abc import Generator
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.dependencies import get_db
from app.database import Base
from app.main import app
from app.models.user import User, UserRole


@pytest.fixture()
def client(tmp_path) -> Generator[TestClient, None, None]:
    database_file = tmp_path / "test_feedback_board.db"
    engine = create_engine(
        f"sqlite:///{database_file}",
        connect_args={"check_same_thread": False},
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    Base.metadata.create_all(bind=engine)

    def override_get_db() -> Generator:
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


def _register_user(client: TestClient) -> dict:
    email = f"{uuid4().hex}@example.com"
    payload = {
        "full_name": "Smoke Test User",
        "email": email,
        "password": "strongpass123",
    }
    response = client.post("/api/v1/auth/register", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["access_token"]
    assert data["user"]["email"] == email
    return data


def _promote_user_to_admin(client: TestClient, email: str) -> None:
    override_get_db = app.dependency_overrides[get_db]
    db = next(override_get_db())
    try:
        user = db.query(User).filter(User.email == email).first()
        assert user is not None
        user.role = UserRole.ADMIN
        db.commit()
    finally:
        db.close()


def test_health_endpoint(client: TestClient) -> None:
    response = client.get("/api/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "healthy"


def test_root_serves_landing_page(client: TestClient) -> None:
    response = client.get("/")
    assert response.status_code == 200
    assert "Dashboard'a Git" in response.text
    assert "landing" in response.text.lower()


def test_dashboard_route_serves_board_ui(client: TestClient) -> None:
    response = client.get("/dashboard")
    assert response.status_code == 200
    assert "Yeni Geri Bildirim" in response.text
    assert "kanbanBoard" in response.text


def test_auth_feedback_and_vote_toggle_flow(client: TestClient) -> None:
    register_data = _register_user(client)
    token = register_data["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    create_response = client.post(
        "/api/v1/feedbacks",
        json={
            "title": "Dark mode for dashboard",
            "description": "Please add dark mode support for better night usage.",
            "category": "feature",
        },
        headers=headers,
    )
    assert create_response.status_code == 201
    feedback = create_response.json()
    feedback_id = feedback["id"]

    first_vote_response = client.post(
        f"/api/v1/feedbacks/{feedback_id}/vote",
        headers=headers,
    )
    assert first_vote_response.status_code == 200
    first_vote = first_vote_response.json()
    assert first_vote["voted"] is True
    assert first_vote["vote_count"] == 1

    second_vote_response = client.post(
        f"/api/v1/feedbacks/{feedback_id}/vote",
        headers=headers,
    )
    assert second_vote_response.status_code == 200
    second_vote = second_vote_response.json()
    assert second_vote["voted"] is False
    assert second_vote["vote_count"] == 0


def test_list_filters_include_status_and_category(client: TestClient) -> None:
    register_data = _register_user(client)
    headers = {"Authorization": f"Bearer {register_data['access_token']}"}

    client.post(
        "/api/v1/feedbacks",
        json={
            "title": "Export board data",
            "description": "Allow exporting feedback data as CSV for reporting.",
            "category": "improvement",
        },
        headers=headers,
    )

    response = client.get("/api/v1/feedbacks?status=open&category=improvement")
    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 1
    assert body["items"][0]["category"] == "improvement"
    assert body["items"][0]["status"] == "open"


def test_admin_can_update_feedback_status(client: TestClient) -> None:
    register_data = _register_user(client)
    _promote_user_to_admin(client, register_data["user"]["email"])
    headers = {"Authorization": f"Bearer {register_data['access_token']}"}

    create_response = client.post(
        "/api/v1/feedbacks",
        json={
            "title": "Support board swimlanes",
            "description": "Add swimlanes to organize roadmap themes better.",
            "category": "feature",
        },
        headers=headers,
    )
    feedback_id = create_response.json()["id"]

    status_response = client.put(
        f"/api/v1/feedbacks/{feedback_id}/status",
        json={"status": "planned"},
        headers=headers,
    )
    assert status_response.status_code == 200
    assert status_response.json()["status"] == "planned"


def test_non_author_cannot_delete_other_users_feedback(client: TestClient) -> None:
    author = _register_user(client)
    other_user = _register_user(client)
    author_headers = {"Authorization": f"Bearer {author['access_token']}"}
    other_headers = {"Authorization": f"Bearer {other_user['access_token']}"}

    create_response = client.post(
        "/api/v1/feedbacks",
        json={
            "title": "Custom notification tones",
            "description": "Allow each workspace to define different notification tones.",
            "category": "improvement",
        },
        headers=author_headers,
    )
    feedback_id = create_response.json()["id"]

    delete_response = client.delete(
        f"/api/v1/feedbacks/{feedback_id}",
        headers=other_headers,
    )
    assert delete_response.status_code == 403
