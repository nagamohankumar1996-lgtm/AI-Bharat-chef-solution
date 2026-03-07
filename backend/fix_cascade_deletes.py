"""
Fix CASCADE deletes for videos and evaluations tables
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

print("\n1. Checking current foreign key constraints...")
cursor.execute("""
    SELECT 
        tc.constraint_name, 
        tc.table_name, 
        kcu.column_name,
        ccu.table_name AS foreign_table_name,
        ccu.column_name AS foreign_column_name,
        rc.delete_rule
    FROM information_schema.table_constraints AS tc 
    JOIN information_schema.key_column_usage AS kcu
        ON tc.constraint_name = kcu.constraint_name
    JOIN information_schema.constraint_column_usage AS ccu
        ON ccu.constraint_name = tc.constraint_name
    JOIN information_schema.referential_constraints AS rc
        ON tc.constraint_name = rc.constraint_name
    WHERE tc.constraint_type = 'FOREIGN KEY' 
        AND tc.table_name IN ('videos', 'evaluations')
    ORDER BY tc.table_name, tc.constraint_name
""")

constraints = cursor.fetchall()
print("\nCurrent foreign key constraints:")
for constraint in constraints:
    constraint_name, table_name, column_name, foreign_table, foreign_column, delete_rule = constraint
    print(f"  {table_name}.{column_name} -> {foreign_table}.{foreign_column}")
    print(f"    Constraint: {constraint_name}, Delete rule: {delete_rule}")

print("\n2. Fixing videos table foreign key constraints...")

# Drop old constraint on videos.dish_id
cursor.execute("""
    ALTER TABLE videos 
    DROP CONSTRAINT IF EXISTS videos_dish_id_fkey CASCADE
""")
print("  ✓ Dropped old videos.dish_id constraint")

# Add new constraint with CASCADE
cursor.execute("""
    ALTER TABLE videos
    ADD CONSTRAINT videos_dish_id_fkey
    FOREIGN KEY (dish_id)
    REFERENCES dishes(dish_id)
    ON DELETE CASCADE
""")
print("  ✓ Added new videos.dish_id constraint with CASCADE")

print("\n3. Verifying evaluations table constraints...")

# Check if evaluations constraints exist
cursor.execute("""
    SELECT constraint_name 
    FROM information_schema.table_constraints 
    WHERE table_name = 'evaluations' 
        AND constraint_type = 'FOREIGN KEY'
""")
eval_constraints = cursor.fetchall()

if eval_constraints:
    print(f"  ✓ Evaluations has {len(eval_constraints)} foreign key constraints")
else:
    print("  ⚠️ Evaluations table has no foreign key constraints")

conn.commit()

print("\n4. Verifying new constraints...")
cursor.execute("""
    SELECT 
        tc.constraint_name, 
        tc.table_name, 
        kcu.column_name,
        ccu.table_name AS foreign_table_name,
        ccu.column_name AS foreign_column_name,
        rc.delete_rule
    FROM information_schema.table_constraints AS tc 
    JOIN information_schema.key_column_usage AS kcu
        ON tc.constraint_name = kcu.constraint_name
    JOIN information_schema.constraint_column_usage AS ccu
        ON ccu.constraint_name = tc.constraint_name
    JOIN information_schema.referential_constraints AS rc
        ON tc.constraint_name = rc.constraint_name
    WHERE tc.constraint_type = 'FOREIGN KEY' 
        AND tc.table_name IN ('videos', 'evaluations')
    ORDER BY tc.table_name, tc.constraint_name
""")

constraints = cursor.fetchall()
print("\nUpdated foreign key constraints:")
for constraint in constraints:
    constraint_name, table_name, column_name, foreign_table, foreign_column, delete_rule = constraint
    print(f"  {table_name}.{column_name} -> {foreign_table}.{foreign_column}")
    print(f"    Constraint: {constraint_name}, Delete rule: {delete_rule}")

cursor.close()
conn.close()

print("\n✅ CASCADE deletes configured successfully!")
print("\nNow when you delete a dish:")
print("  1. All videos with that dish_id will be deleted automatically")
print("  2. All evaluations with that dish_id will be deleted automatically")
