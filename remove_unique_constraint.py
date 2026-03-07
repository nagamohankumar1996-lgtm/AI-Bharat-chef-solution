"""
Remove unique constraint from dishes.name column
This allows multiple dishes with the same name (expert vs trainee)
"""
import sys
sys.path.append('backend')

from sqlalchemy import create_engine, text
from config import settings

def remove_unique_constraint():
    """Remove unique constraint from dishes.name"""
    
    engine = create_engine(settings.DATABASE_URL)
    
    try:
        with engine.connect() as conn:
            print("Removing unique constraint from dishes.name...")
            
            # Drop the unique index
            conn.execute(text("DROP INDEX IF EXISTS ix_dishes_name CASCADE;"))
            conn.commit()
            print("✅ Dropped unique index ix_dishes_name")
            
            # Recreate as non-unique index
            conn.execute(text("CREATE INDEX IF NOT EXISTS ix_dishes_name ON dishes(name);"))
            conn.commit()
            print("✅ Created non-unique index ix_dishes_name")
            
            print("\n✅ SUCCESS: dishes.name can now have duplicates")
            print("This allows expert and trainee dishes with same name")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False
    
    return True

if __name__ == "__main__":
    print("=== Remove Unique Constraint from dishes.name ===\n")
    success = remove_unique_constraint()
    
    if success:
        print("\n=== Next Steps ===")
        print("1. Update backend/models/dish.py to remove unique=True")
        print("2. Try uploading expert video again")
        print("3. Should now work! ✅")
    else:
        print("\n❌ Migration failed. Check error above.")
