"""
Fix all timestamp columns to have proper defaults in database
"""
import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()

# Database connection
conn = psycopg2.connect(
    host=os.getenv('DB_HOST'),
    port=os.getenv('DB_PORT', 5432),
    database=os.getenv('DB_NAME'),
    user=os.getenv('DB_USER'),
    password=os.getenv('DB_PASSWORD')
)

cursor = conn.cursor()

try:
    print("=" * 60)
    print("FIXING ALL TIMESTAMP COLUMNS")
    print("=" * 60)
    
    # Fix dishes table
    print("\n1. DISHES TABLE")
    print("-" * 60)
    
    cursor.execute("""
        ALTER TABLE dishes 
        ALTER COLUMN created_at SET DEFAULT CURRENT_TIMESTAMP,
        ALTER COLUMN updated_at SET DEFAULT CURRENT_TIMESTAMP;
    """)
    print("✅ Added defaults to dishes.created_at and dishes.updated_at")
    
    # Fix videos table
    print("\n2. VIDEOS TABLE")
    print("-" * 60)
    
    # Check if columns exist first
    cursor.execute("""
        SELECT column_name 
        FROM information_schema.columns
        WHERE table_name = 'videos'
        AND column_name IN ('created_at', 'updated_at', 'upload_timestamp');
    """)
    video_columns = [row[0] for row in cursor.fetchall()]
    
    if 'created_at' in video_columns:
        cursor.execute("""
            ALTER TABLE videos 
            ALTER COLUMN created_at SET DEFAULT CURRENT_TIMESTAMP;
        """)
        print("✅ Added default to videos.created_at")
    
    if 'updated_at' in video_columns:
        cursor.execute("""
            ALTER TABLE videos 
            ALTER COLUMN updated_at SET DEFAULT CURRENT_TIMESTAMP;
        """)
        print("✅ Added default to videos.updated_at")
    
    if 'upload_timestamp' in video_columns:
        cursor.execute("""
            ALTER TABLE videos 
            ALTER COLUMN upload_timestamp SET DEFAULT CURRENT_TIMESTAMP;
        """)
        print("✅ Added default to videos.upload_timestamp")
    
    # Fix evaluations table
    print("\n3. EVALUATIONS TABLE")
    print("-" * 60)
    
    cursor.execute("""
        SELECT column_name 
        FROM information_schema.columns
        WHERE table_name = 'evaluations'
        AND column_name = 'created_at';
    """)
    
    if cursor.fetchone():
        cursor.execute("""
            ALTER TABLE evaluations 
            ALTER COLUMN created_at SET DEFAULT CURRENT_TIMESTAMP;
        """)
        print("✅ Added default to evaluations.created_at")
    
    conn.commit()
    
    # Verify all changes
    print("\n" + "=" * 60)
    print("VERIFICATION")
    print("=" * 60)
    
    for table in ['dishes', 'videos', 'evaluations']:
        cursor.execute("""
            SELECT column_name, column_default, is_nullable
            FROM information_schema.columns
            WHERE table_name = %s
            AND column_name LIKE '%%_at'
            OR column_name = 'upload_timestamp'
            ORDER BY column_name;
        """, (table,))
        
        results = cursor.fetchall()
        if results:
            print(f"\n{table.upper()}:")
            for row in results:
                default = row[1] if row[1] else 'NONE'
                print(f"  {row[0]}: default={default}, nullable={row[2]}")
    
    print("\n" + "=" * 60)
    print("✅ ALL TIMESTAMP COLUMNS FIXED!")
    print("=" * 60)
    
except Exception as e:
    print(f"\n❌ Error: {e}")
    import traceback
    traceback.print_exc()
    conn.rollback()
finally:
    cursor.close()
    conn.close()
