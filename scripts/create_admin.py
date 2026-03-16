"""Create or promote an admin user from the command line."""

import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.database import Base, SessionLocal, engine
from app.models.user import User, UserRole
from app.services.auth import hash_password


def main() -> None:
    parser = argparse.ArgumentParser(description="Create or promote an admin user.")
    parser.add_argument("--email", required=True, help="Admin email address")
    parser.add_argument("--password", required=True, help="Admin password")
    parser.add_argument("--full-name", default="Administrator", help="Admin full name")
    args = parser.parse_args()

    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        email = args.email.strip().lower()
        user = db.query(User).filter(User.email == email).first()

        if user is None:
            user = User(
                full_name=args.full_name.strip(),
                email=email,
                hashed_password=hash_password(args.password),
                role=UserRole.ADMIN,
            )
            db.add(user)
        else:
            user.full_name = args.full_name.strip() or user.full_name
            user.hashed_password = hash_password(args.password)
            user.role = UserRole.ADMIN

        db.commit()
        db.refresh(user)
        print(f"Admin ready: {user.email} (id={user.id})")
    finally:
        db.close()


if __name__ == "__main__":
    main()