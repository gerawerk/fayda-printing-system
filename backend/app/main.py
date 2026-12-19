from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.audit import router as audit_router
from app.api.dates import router as dates_router
from app.api.documents import router as documents_router
from app.api.health import router as health_router
from app.api.rendering import router as rendering_router
from app.api.printing import router as printing_router
from app.api.validation import router as validation_router
from app.core.config import get_settings
from app.core.logging import configure_logging


def create_app() -> FastAPI:
    """Build and configure the FastAPI application instance."""
    settings = get_settings()
    configure_logging(settings.log_level)

    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        docs_url="/docs",
        redoc_url="/redoc",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(health_router, prefix="/api/v1")
    app.include_router(validation_router, prefix="/api/v1")
    app.include_router(dates_router, prefix="/api/v1")
    app.include_router(documents_router, prefix="/api/v1")
    app.include_router(rendering_router, prefix="/api/v1")
    app.include_router(audit_router, prefix="/api/v1")
    app.include_router(printing_router, prefix="/api/v1")
    app.include_router(health_router)
    return app


app = create_app()
