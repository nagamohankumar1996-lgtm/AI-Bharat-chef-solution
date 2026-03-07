"""
Fix evaluations table - add missing id column
"""
import psycopg2
import os
import sys

# Add parent directory to path
sys.path.insert(0, '/opt/bharatchef/backend')

from config import settings

print("Connecting to database...")
conn = psycopg2.connect(
    host=settings.DB_HOST,
    port=settings.DB_PORT,
    database=settings.DB_NAME,
    user=settings.DB_USERNAME,
    password=settings.DB_PASSWORD
)
conn.autocommit = True
cursor = conn.cursor()

print("\n1. Checking current evaluations table structure...")
cursor.execute("""
    SELECT column_name, data_type 
    FROM information_schema.columns 
    WHERE table_name = 'evaluations'
    ORDER BY ordinal_position;
""")
columns = cursor.fetchall()
print("Current columns:")
for col in columns:
    print(f"  - {col[0]}: {col[1]}")

# Check if id column exists
has_id = any(col[0] == 'id' for col in columns)

if not has_id:
    print("\n2. Adding id column as primary key...")
    
    # First, check if there's any data
    cursor.execute("SELECT COUNT(*) FROM evaluations;")
    count = cursor.fetchone()[0]
    print(f"   Found {count} existing rows")
    
    if count > 0:
        print("   Creating backup of existing data...")
        cursor.execute("""
            CREATE TABLE evaluations_backup AS 
            SELECT * FROM evaluations;
        """)
        print("   ✓ Backup created")
    
    # Drop the table and recreate with proper structure
    print("   Dropping and recreating evaluations table...")
    cursor.execute("DROP TABLE IF EXISTS evaluations CASCADE;")
    
    cursor.execute("""
        CREATE TABLE evaluations (
            id SERIAL PRIMARY KEY,
            trainee_video_id VARCHAR,
            dish_id INTEGER,
            overall_score FLOAT,
            action_score FLOAT,
            timing_score FLOAT,
            technique_score FLOAT,
            visual_score FLOAT,
            results JSON,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (trainee_video_id) REFERENCES videos(video_id) ON DELETE CASCADE,
            FOREIGN KEY (dish_id) REFERENCES dishes(id) ON DELETE CASCADE
        );
    """)
    print("   ✓ Table recreated with id column")
    
    if count > 0:
        print("   Restoring data from backup...")
        cursor.execute("""
            INSERT INTO evaluations 
            (trainee_video_id, dish_id, overall_score, action_score, timing_score, 
             technique_score, visual_score, results, created_at)
            SELECT trainee_video_id, dish_id, overall_score, action_score, timing_score,
                   technique_score, visual_score, results, created_at
            FROM evaluations_backup;
        """)
        print(f"   ✓ Restored {count} rows")
        
        cursor.execute("DROP TABLE evaluations_backup;")
        print("   ✓ Backup table dropped")
else:
    print("\n✓ id column already exists!")

print("\n3. Verifying final structure...")
cursor.execute("""
    SELECT column_name, data_type, is_nullable
    FROM information_schema.columns 
    WHERE table_name = 'evaluations'
    ORDER BY ordinal_position;
""")
columns = cursor.fetchall()
print("Final columns:")
for col in columns:
    print(f"  - {col[0]}: {col[1]} (nullable: {col[2]})")

print("\n✅ Evaluations table fixed!")

cursor.close()
conn.close()
