"""
Create conversations table for chat functionality
"""
import sys
sys.path.append('backend')

from sqlalchemy import create_engine, text
from config import settings

def create_conversations_table():
    """Create conversations table"""
    
    engine = create_engine(settings.DATABASE_URL)
    
    try:
        with engine.connect() as conn:
            print("Creating conversations table...")
            
            # Create conversations table
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS conversations (
                    id SERIAL PRIMARY KEY,
                    session_id VARCHAR UNIQUE NOT NULL,
                    workflow VARCHAR NOT NULL,
                    stage VARCHAR NOT NULL DEFAULT 'initial',
                    state JSONB NOT NULL DEFAULT '{}',
                    history JSONB NOT NULL DEFAULT '[]',
                    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
                    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
                );
            """))
            conn.commit()
            print("✅ Created conversations table")
            
            # Create indexes
            conn.execute(text("CREATE INDEX IF NOT EXISTS idx_conversations_session_id ON conversations(session_id);"))
            conn.execute(text("CREATE INDEX IF NOT EXISTS idx_conversations_workflow ON conversations(workflow);"))
            conn.commit()
            print("✅ Created indexes")
            
            print("\n✅ SUCCESS: Conversations table ready for chat functionality")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False
    
    return True

if __name__ == "__main__":
    print("=== Create Conversations Table ===\n")
    success = create_conversations_table()
    
    if success:
        print("\n=== Next Steps ===")
        print("1. Deploy backend files to EC2")
        print("2. Run this script on EC2")
        print("3. Restart API")
        print("4. Test chat endpoints")
    else:
        print("\n❌ Migration failed. Check error above.")
