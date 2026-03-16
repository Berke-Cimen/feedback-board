"""FastAPI application factory — entry point for the Feedback Board API."""

import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app.config import get_settings
from app.database import Base, engine
from app.logging import configure_logging
from app.rate_limit import limiter
from app.routers import auth, feedbacks

settings = get_settings()
configure_logging(settings.DEBUG)
logger = logging.getLogger("feedback_board")


# ── Lifespan ──────────────────────────────────────────────────────────────────


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup/shutdown lifecycle.

    Creates local development tables when using SQLite.
    """
    if settings.APP_ENV in {"development", "test"} and settings.DATABASE_URL.startswith(
        "sqlite"
    ):
        Base.metadata.create_all(bind=engine)
        logger.info("SQLite schema ensured for local environment")
    else:
        logger.info("Skipping automatic schema creation; run Alembic migrations")
    yield
    logger.info("Application shutdown complete")


# ── App Creation ──────────────────────────────────────────────────────────────

app = FastAPI(
    title=settings.APP_NAME,
    description=(
        "🗳️ A product feedback and voting board API. "
        "Collect user feedback, vote on features, and track progress "
        "with a Kanban-style board."
    ),
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/api/docs",
    redoc_url="/api/redoc",
)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# ── CORS Middleware ───────────────────────────────────────────────────────────

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=settings.CORS_ALLOW_METHODS,
    allow_headers=settings.CORS_ALLOW_HEADERS,
)

# ── Routers ───────────────────────────────────────────────────────────────────

app.include_router(auth.router)
app.include_router(feedbacks.router)

# ── Frontend Static Files ────────────────────────────────────────────────────

FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"
LANDING_PAGE = FRONTEND_DIR / "landing.html"
DASHBOARD_PAGE = FRONTEND_DIR / "index.html"


@app.get("/", include_in_schema=False)
async def serve_frontend():
    """Serve the public landing page."""
    return FileResponse(LANDING_PAGE)


@app.get("/dashboard", include_in_schema=False)
async def serve_dashboard():
    """Serve the authenticated dashboard frontend."""
    return FileResponse(DASHBOARD_PAGE)


# Mount static assets if any exist in the future
if FRONTEND_DIR.exists():
    app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")


# ── Health Check ──────────────────────────────────────────────────────────────


@app.get("/api/health", tags=["System"])
async def health_check():
    """Health check endpoint for monitoring."""
    return {"status": "healthy", "app": settings.APP_NAME, "version": "1.0.0"}
