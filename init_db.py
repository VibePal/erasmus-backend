"""
Database initialization script.
Run this script to create all database tables.
"""
from app.db.database import Base, engine
from app.models.user import User
from app.models.onboarding import Onboarding
from app.models.processing import Processing

def init_db():
    """Create all database tables."""
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("✓ Database tables created successfully!")
    print("\nTables created:")
    print("  - users")
    print("  - onboardings")
    print("  - processings")

if __name__ == "__main__":
    init_db()

