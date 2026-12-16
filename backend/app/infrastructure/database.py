from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from sqlalchemy.orm import sessionmaker

from app.core.config import get_settings


def get_engine() -> Engine:
    """Create a SQLAlchemy engine from current settings."""
    settings = get_settings()
    return create_engine(settings.database_url, pool_pre_ping=True)


def get_session_factory() -> sessionmaker:
    """Return a configured SQLAlchemy sessionmaker."""
    return sessionmaker(autocommit=False, autoflush=False, bind=get_engine())


def check_database_connection() -> bool:
    """Verify database connectivity without exposing credentials or PII."""
    engine = get_engine()
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return True
    except Exception:
        return False
    finally:
        engine.dispose()
