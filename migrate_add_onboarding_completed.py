"""
Migration script to add onboarding_completed column to users table.
Run this script once to add the new column to existing databases.

For new databases, the column will be created automatically when tables are created.
"""
from sqlalchemy import text
from app.db.database import engine
from app.core.config import settings

def migrate():
    """Add onboarding_completed column to users table if it doesn't exist."""
    print("Running migration: Add onboarding_completed column to users table...")
    
    try:
        with engine.connect() as conn:
            # Check if column already exists (for PostgreSQL)
            if "postgresql" in settings.DATABASE_URL.lower():
                result = conn.execute(text("""
                    SELECT column_name 
                    FROM information_schema.columns 
                    WHERE table_name='users' AND column_name='onboarding_completed'
                """))
                if result.fetchone():
                    print("✓ Column 'onboarding_completed' already exists. Skipping migration.")
                    return
            
            # Add the column with default value False
            conn.execute(text("""
                ALTER TABLE users 
                ADD COLUMN IF NOT EXISTS onboarding_completed BOOLEAN NOT NULL DEFAULT FALSE
            """))
            conn.commit()
            print("✓ Successfully added 'onboarding_completed' column to users table!")
            
            # Update existing users who have onboarding records to mark them as completed
            print("Updating existing users with onboarding records...")
            conn.execute(text("""
                UPDATE users 
                SET onboarding_completed = TRUE 
                WHERE id IN (
                    SELECT DISTINCT user_id 
                    FROM onboardings 
                    WHERE completed = TRUE
                )
            """))
            conn.commit()
            print("✓ Updated existing users with completed onboarding records!")
            
    except Exception as e:
        print(f"✗ Migration failed: {str(e)}")
        raise

if __name__ == "__main__":
    migrate()

