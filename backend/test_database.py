"""
Database Connection Test Script
Tests connection to PostgreSQL database
"""
import sys
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add backend to path
sys.path.insert(0, os.path.dirname(__file__))

from models.base import engine, SessionLocal
from sqlalchemy import text
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_connection():
    """Test database connection"""
    try:
        logger.info("Testing database connection...")
        
        # Test connection
        with engine.connect() as conn:
            result = conn.execute(text("SELECT version();"))
            version = result.fetchone()[0]
            logger.info(f"✓ Connected to PostgreSQL!")
            logger.info(f"Version: {version}")
        
        # Test session
        db = SessionLocal()
        try:
            result = db.execute(text("SELECT current_database();"))
            db_name = result.fetchone()[0]
            logger.info(f"✓ Current database: {db_name}")
        finally:
            db.close()
        
        logger.info("✓ Database connection test successful!")
        return True
        
    except Exception as e:
        logger.error(f"✗ Database connection failed: {e}")
        return False

if __name__ == "__main__":
    success = test_connection()
    sys.exit(0 if success else 1)
