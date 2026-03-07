"""
Add missing columns to database:
1. dishes.expected_duration
2. dishes.expected_steps
3. videos.video_type
"""
import sys
import os

# Add parent directory to path to import config
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import settings
import psycopg2

print("Connecting to database...")
print(f"Host: {settings.DB_HOST}")
print(f"Database: {settings.DB_NAME}")
print(f"User: {settings.DB_USERNAME}")

try:
    conn = psycopg2.connect(
        host=settings.DB_HOST,
        port=settings.DB_PORT,
        database=settings.DB_NAME,
        user=settings.DB_USERNAME,
        password=settings.DB_PASSWORD
    )
    cursor = conn.cursor()
    
    print("✅ Connected successfully!")
    print("")
    print("Adding missing columns...")
    
    # Add expected_duration to dishes table
    try:
        cursor.execute("""
            ALTER TABLE dishes 
            ADD COLUMN IF NOT EXISTS expected_duration INTEGER;
        """)
        print("✅ Added dishes.expected_duration")
    except Exception as e:
        print(f"⚠️  dishes.expected_duration: {e}")
    
    # Add expected_steps to dishes table
    try:
        cursor.execute("""
            ALTER TABLE dishes 
            ADD COLUMN IF NOT EXISTS expected_steps JSON;
        """)
        print("✅ Added dishes.expected_steps")
    except Exception as e:
        print(f"⚠️  dishes.expected_steps: {e}")
    
    # Add video_type to videos table
    try:
        cursor.execute("""
            ALTER TABLE videos 
            ADD COLUMN IF NOT EXISTS video_type VARCHAR(20) DEFAULT 'TRAINEE';
        """)
        print("✅ Added videos.video_type")
    except Exception as e:
        print(f"⚠️  videos.video_type: {e}")
    
    # Update existing expert videos
    try:
        cursor.execute("""
            UPDATE videos 
            SET video_type = 'EXPERT' 
            WHERE video_id LIKE 'expert_%';
        """)
        print(f"✅ Updated {cursor.rowcount} expert videos")
    except Exception as e:
        print(f"⚠️  Update expert videos: {e}")
    
    # Update existing trainee videos
    try:
        cursor.execute("""
            UPDATE videos 
            SET video_type = 'TRAINEE' 
            WHERE video_id LIKE 'trainee_%';
        """)
        print(f"✅ Updated {cursor.rowcount} trainee videos")
    except Exception as e:
        print(f"⚠️  Update trainee videos: {e}")
    
    # Commit changes
    conn.commit()
    cursor.close()
    conn.close()
    
    print("")
    print("✅ Database migration complete!")
    print("")
    print("New columns added:")
    print("  • dishes.expected_duration (INTEGER)")
    print("  • dishes.expected_steps (JSON)")
    print("  • videos.video_type (VARCHAR)")
    
except Exception as e:
    print(f"❌ Error: {e}")
    print("")
    print("Please check:")
    print("  1. Database credentials in .env file")
    print("  2. Database is accessible from EC2")
    print("  3. User has ALTER TABLE permissions")
    sys.exit(1)
