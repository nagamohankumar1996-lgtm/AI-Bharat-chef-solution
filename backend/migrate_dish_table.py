"""
Migrate dish table to new schema
"""
from sqlalchemy import text
from dotenv import load_dotenv
import os
import logging

# Load environment variables
load_dotenv()

# Now import after loading .env
from models.base import engine

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def migrate_dish_table():
    """Migrate dish table to new schema"""
    
    migrations = [
        # Rename dish_name to name
        "ALTER TABLE dishes RENAME COLUMN dish_name TO name;",
        
        # Add new columns if they don't exist
        "ALTER TABLE dishes ADD COLUMN IF NOT EXISTS cuisine_type VARCHAR;",
        "ALTER TABLE dishes ADD COLUMN IF NOT EXISTS prep_time INTEGER;",
        "ALTER TABLE dishes ADD COLUMN IF NOT EXISTS cook_time INTEGER;",
        "ALTER TABLE dishes ADD COLUMN IF NOT EXISTS servings INTEGER;",
        "ALTER TABLE dishes ADD COLUMN IF NOT EXISTS expert_video_id INTEGER;",
        "ALTER TABLE dishes ADD COLUMN IF NOT EXISTS created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW();",
        "ALTER TABLE dishes ADD COLUMN IF NOT EXISTS updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW();",
        
        # Rename expected_ingredients to ingredients
        "ALTER TABLE dishes RENAME COLUMN expected_ingredients TO ingredients;",
        
        # Rename recipe_steps to steps
        "ALTER TABLE dishes RENAME COLUMN recipe_steps TO steps;",
        
        # Add tags column
        "ALTER TABLE dishes ADD COLUMN IF NOT EXISTS tags JSON;",
        
        # Drop expected_actions column (not needed)
        "ALTER TABLE dishes DROP COLUMN IF EXISTS expected_actions;",
    ]
    
    with engine.connect() as conn:
        for migration in migrations:
            try:
                logger.info(f"Executing: {migration}")
                conn.execute(text(migration))
                conn.commit()
                logger.info("✅ Success")
            except Exception as e:
                logger.warning(f"⚠️ Migration failed (may already be applied): {e}")
                conn.rollback()
    
    logger.info("✅ Migration complete!")

if __name__ == "__main__":
    migrate_dish_table()
