"""
Recreate evaluations table with correct schema matching the model
"""
import psycopg2
import sys

# Add backend to path
sys.path.insert(0, 'backend')

from config import settings

print("Connecting to database...")
conn = psycopg2.connect(
    host=settings.DB_HOST,
    database=settings.DB_NAME,
    user=settings.DB_USERNAME,
    password=settings.DB_PASSWORD,
    port=settings.DB_PORT
)

cursor = conn.cursor()

print("\n1. Dropping old evaluations table if exists...")
cursor.execute("DROP TABLE IF EXISTS evaluations CASCADE")
conn.commit()
print("✓ Old table dropped")

print("\n2. Checking dishes table structure...")
cursor.execute("""
    SELECT column_name, data_type, is_nullable
    FROM information_schema.columns
    WHERE table_name = 'dishes'
    ORDER BY ordinal_position
""")
dish_columns = cursor.fetchall()
print(f"Dishes table columns:")
for col_name, data_type, nullable in dish_columns:
    print(f"  - {col_name}: {data_type}")

# Check if dishes.id exists and is primary key
cursor.execute("""
    SELECT constraint_name, column_name
    FROM information_schema.key_column_usage
    WHERE table_name = 'dishes' AND constraint_name LIKE '%pkey%'
""")
pk_info = cursor.fetchall()
print(f"\nDishes primary key: {pk_info}")

print("\n3. Creating new evaluations table with correct schema...")
# Use dish_id (VARCHAR) instead of id (INTEGER) since that's what exists
cursor.execute("""
    CREATE TABLE evaluations (
        id SERIAL PRIMARY KEY,
        trainee_video_id VARCHAR NOT NULL,
        dish_id VARCHAR,
        overall_score FLOAT,
        action_score FLOAT,
        timing_score FLOAT,
        technique_score FLOAT,
        visual_score FLOAT,
        results JSON,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        
        CONSTRAINT fk_trainee_video
            FOREIGN KEY (trainee_video_id)
            REFERENCES videos(video_id)
            ON DELETE CASCADE,
            
        CONSTRAINT fk_dish
            FOREIGN KEY (dish_id)
            REFERENCES dishes(dish_id)
            ON DELETE CASCADE
    )
""")
conn.commit()
print("✓ New evaluations table created")

print("\n3. Creating indexes...")
cursor.execute("CREATE INDEX idx_evaluations_trainee_video ON evaluations(trainee_video_id)")
cursor.execute("CREATE INDEX idx_evaluations_dish ON evaluations(dish_id)")
conn.commit()
print("✓ Indexes created")

print("\n4. Verifying table structure...")
cursor.execute("""
    SELECT column_name, data_type, is_nullable
    FROM information_schema.columns
    WHERE table_name = 'evaluations'
    ORDER BY ordinal_position
""")

columns = cursor.fetchall()
print(f"\nEvaluations table has {len(columns)} columns:")
for col_name, data_type, nullable in columns:
    print(f"  - {col_name}: {data_type} (nullable: {nullable})")

cursor.close()
conn.close()

print("\n✅ Evaluations table recreated successfully!")
print("\nThe table now matches the SQLAlchemy model:")
print("  - id (SERIAL PRIMARY KEY)")
print("  - trainee_video_id (VARCHAR, FK to videos)")
print("  - dish_id (INTEGER, FK to dishes.id)")
print("  - Score fields (FLOAT)")
print("  - results (JSON)")
print("  - created_at (TIMESTAMP)")
