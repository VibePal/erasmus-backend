from sqlalchemy import create_engine, event
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

# Create database engine with connection pooling settings
# pool_pre_ping: Checks if connection is alive before using it (handles closed connections)
# pool_recycle: Recycle connections after 3600 seconds (1 hour) to avoid stale connections
# pool_size: Number of connections to keep open
# max_overflow: Additional connections that can be created beyond pool_size
# echo: Set to True for SQL query logging (useful for debugging)
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,  # Validate connections before using them
    pool_recycle=3600,   # Recycle connections after 1 hour
    pool_size=10,        # Number of connections to maintain
    max_overflow=20,     # Additional connections beyond pool_size
    connect_args={
        "connect_timeout": 10,  # Connection timeout in seconds
    } if "postgresql" in settings.DATABASE_URL.lower() else {},
    echo=False  # Set to True for SQL query logging (useful for debugging)
)

# Create session local class
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create base class for models
Base = declarative_base()


# Event listener to log connection events (for debugging)
@event.listens_for(engine, "connect")
def set_sqlite_pragma(dbapi_conn, connection_record):
    """Set connection parameters for PostgreSQL if needed."""
    if "postgresql" in settings.DATABASE_URL.lower():
        try:
            # Disable SSL mode if not required (for local development)
            # For production, you should keep SSL enabled
            # dbapi_conn.set_session(autocommit=True)
            pass
        except Exception as e:
            logger.warning(f"Error setting connection parameters: {e}")


# Dependency to get database session
def get_db():
    """
    Database dependency that yields a database session.
    Automatically handles session closing and connection errors.
    """
    db = SessionLocal()
    try:
        yield db
        db.commit()  # Commit if no exceptions occurred
    except Exception as e:
        db.rollback()  # Rollback on any exception
        logger.error(f"Database session error: {e}")
        raise
    finally:
        db.close()  # Always close the session

