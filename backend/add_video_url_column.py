"""
Add video_url column to videos table
"""
import sys
sys.path.insert(0, '/opt/bharatchef/backend')

from sqlalchemy import text
from models.base import SessionLocal

def add_video_url_column():
    """Add video_url column to videos table"""
    db = SessionLocal()
    
    try:
        print("Checking if video_url column exists...")
        
        # Check if column exists
        result = db.execute(text("""
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name='videos' AND column_name='video_url'
        """))
        
        if result.fetchone():
            print("✅ video_url column already exists!")
            return
        
        print("Adding video_url column...")
        
        # Add the column
        db.execute(text("""
            ALTER TABLE videos 
            ADD COLUMN video_url VARCHAR
        """))
        
        db.commit()
        print("✅ video_url column added successfully!")
        
        # Show current columns
        result = db.execute(text("""
            SELECT column_name, data_type, is_nullable
            FROM information_schema.columns 
            WHERE table_name='videos'
            ORDER BY ordinal_position
        """))
        
        print("\nCurrent videos table columns:")
        for row in result:
            print(f"  {row[0]:20} {row[1]:15} nullable={row[2]}")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    add_video_url_column()
