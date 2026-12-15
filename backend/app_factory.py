"""FastAPI application factory for modular initialization and testing."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import settings
from exceptions import register_exception_handlers


def create_app() -> FastAPI:
    """Create and configure a FastAPI application instance."""
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    register_exception_handlers(app)

    @app.get("/health", tags=["Health"])
    def health_check():
        return {"status": "healthy", "service": settings.app_name, "version": settings.app_version}

    return app
