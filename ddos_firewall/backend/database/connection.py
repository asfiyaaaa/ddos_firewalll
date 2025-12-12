"""Database connection and session management."""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from backend.config import settings

# Create database engine (lazy connection)
def get_database_url():
    """Get database URL from settings."""
    from urllib.parse import quote_plus
    # URL encode password to handle special characters like @, #, etc.
    encoded_password = quote_plus(settings.DB_PASSWORD) if settings.DB_PASSWORD else ""
    return (
        f"mysql+pymysql://{settings.DB_USER}:{encoded_password}"
        f"@{settings.DB_HOST}:{settings.DB_PORT}/{settings.DB_NAME}"
    )

try:
    engine = create_engine(
        get_database_url(),
        pool_pre_ping=True,
        pool_recycle=3600,
        echo=settings.DEBUG,
        connect_args={"connect_timeout": 5}
    )
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
except Exception as e:
    print(f"Warning: Could not create database engine: {e}")
    engine = None
    SessionLocal = None
Base = declarative_base()


def get_db():
    """Dependency for getting database session."""
    if engine is None or SessionLocal is None:
        raise Exception("Database engine not available")
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

