import psycopg2
from config import settings

print("Connecting to database...")
print(f"Host: {settings.DB_HOST}")
print(f"Database: {settings.DB_NAME}")
print(f"User: {settings.DB_USERNAME}")
print("")

conn = psycopg2.connect(
    host=settings.DB_HOST,
    port=settings.DB_PORT,
    database=settings.DB_NAME,
    user=settings.DB_USERNAME,
    password=settings.DB_PASSWORD
)

cursor = conn.cursor()

print("=" * 80)
print("CHECKING FOREIGN KEY RELATIONSHIPS")
print("=" * 80)

# Check foreign keys
cursor.execute("""
    SELECT tc.table_name, kcu.column_name, ccu.table_name, ccu.column_name, tc.constraint_name
    FROM information_schema.table_constraints AS tc
    JOIN information_schema.key_column_usage AS kcu ON tc.constraint_name = kcu.constraint_name
    JOIN information_schema.constraint_column_usage AS ccu ON ccu.constraint_name = tc.constraint_name
    WHERE tc.constraint_type = 'FOREIGN KEY' AND tc.table_name IN ('videos', 'evaluations')
""")

fks = cursor.fetchall()

print("\n1. EXISTING FOREIGN KEY CONSTRAINTS:")
print("-" * 80)
if fks:
    for fk in fks:
        print(f"   {fk[0]}.{fk[1]} -> {fk[2]}.{fk[3]} ({fk[4]})")
else:
    print("   ⚠ No foreign key constraints found!")

# Check dishes primary key
cursor.execute("""
    SELECT column_name FROM information_schema.key_column_usage
    WHERE table_name = 'dishes' AND constraint_name LIKE '%pkey%'
""")
pk = cursor.fetchone()
print(f"\n2. DISHES TABLE PRIMARY KEY:")
print("-" * 80)
print(f"   Primary key: {pk[0] if pk else 'NOT FOUND'}")

# Check if dishes has both id and dish_id
cursor.execute("""
    SELECT column_name, data_type FROM information_schema.columns
    WHERE table_name = 'dishes' AND column_name IN ('id', 'dish_id')
""")
dish_cols = cursor.fetchall()
print(f"\n3. DISHES TABLE KEY COLUMNS:")
print("-" * 80)
for col in dish_cols:
    print(f"   {col[0]}: {col[1]}")

print("\n" + "=" * 80)
print("RECOMMENDATION:")
print("=" * 80)

if not fks:
    print("⚠ NO FOREIGN KEYS FOUND - Need to add them!")
    print("→ Run the fix script to add foreign key constraints")
else:
    print("✓ Foreign keys exist")
    for fk in fks:
        if fk[3] == 'id':
            print(f"✓ {fk[0]}.{fk[1]} correctly references dishes.id")
        else:
            print(f"⚠ {fk[0]}.{fk[1]} references dishes.{fk[3]} (should be 'id')")

cursor.close()
conn.close()
