from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application configuration loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = Field(
        default="Fayda Authorized PDF-to-CR80 Printing System",
        description="Human-readable service name.",
    )
    app_env: Literal["development", "staging", "production", "test"] = Field(
        default="development",
        description="Deployment environment.",
    )
    app_version: str = Field(default="0.1.0", description="Semantic version of the API.")
    log_level: str = Field(default="INFO", description="Root logging level.")

    backend_host: str = Field(default="0.0.0.0", description="Bind host for Uvicorn.")
    backend_port: int = Field(default=8000, description="Bind port for Uvicorn.")
    cors_origins: str = Field(
        default="http://localhost:3000",
        description="Comma-separated list of allowed CORS origins.",
    )

    max_upload_size_mb: int = Field(
        default=10,
        ge=1,
        le=50,
        description="Maximum allowed PDF upload size in megabytes.",
    )
    max_pdf_pages: int = Field(
        default=10,
        ge=1,
        le=100,
        description="Maximum allowed page count to guard against malformed/bomb PDFs.",
    )
    reject_scanned_pdf: bool = Field(
        default=True,
        description="Reject image-only scanned PDFs requiring OCR.",
    )

    database_url: str = Field(
        default="postgresql+psycopg://fayda_app:change_me_in_production@localhost:5432/fayda_printing",
        description="SQLAlchemy connection URL for non-PII job metadata and audit logs.",
    )

    print_mode: Literal["SAMPLE", "OFFICIAL"] = Field(
        default="SAMPLE",
        description="Rendering mode. OFFICIAL requires approved Fayda templates and specs.",
    )
    approved_templates_dir: str = Field(
        default="/app/assets/approved_templates",
        description="Directory containing approved Fayda card templates.",
    )
    fonts_dir: str = Field(
        default="/app/assets/fonts",
        description="Directory containing Noto Sans Ethiopic and other approved fonts.",
    )
    auth_required: bool = Field(
        default=False,
        description="Enforce API token authentication and RBAC (must be True in production).",
    )
    operator_api_key: str | None = Field(
        default=None,
        description="API key for operator role (set via environment, never hardcode).",
    )
    admin_api_key: str | None = Field(
        default=None,
        description="API key for admin/supervisor role (set via environment, never hardcode).",
    )
    rate_limit_per_minute: int = Field(
        default=60,
        ge=1,
        le=10000,
        description="Maximum requests per minute per client IP on protected endpoints.",
    )

    @property
    def cors_origin_list(self) -> list[str]:
        """Parse comma-separated CORS origins into a clean list."""
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings instance."""
    return Settings()
