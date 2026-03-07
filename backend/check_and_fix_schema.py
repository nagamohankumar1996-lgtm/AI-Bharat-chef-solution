"""
Check and display actual database schema for evaluations table
"""
import sys
sys.path.insert(0, '/opt/bharatchef/backend')

from sqlalchemy import inspect, text
from models.base import engine, SessionLocal

def check_schema():
    """Check actual database schema"""
    inspector = inspect(engine)
    
    print("=" * 60)
    print("EVALUATIONS TABLE SCHEMA")
    print("=" * 60)
    
    if 'evaluations' in inspector.get_table_names():
        columns = inspector.get_columns('evaluations')
        print("\nColumns:")
        for col in columns:
            print(f"  {col['name']:25} {str(col['type']):20} nullable={col['nullable']}")
        
        print("\nForeign Keys:")
        fks = inspector.get_foreign_keys('evaluations')
        for fk in fks:
            print(f"  {fk['constrained_columns']} -> {fk['referred_table']}.{fk['referred_columns']}")
    else:
        print("Table 'evaluations' does not exist!")
        print("\nCreating evaluations table...")
        
        # Create table
        from models.evaluation import Evaluation
        from models.base import Base
        Base.metadata.create_all(engine, tables=[Evaluation.__table__])
        print("✅ Table created!")

if __name__ == "__main__":
    check_schema()
