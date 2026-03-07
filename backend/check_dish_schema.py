"""Check the actual database schema for dishes table"""
import sys
sys.path.insert(0, '/opt/bharatchef/backend')

from sqlalchemy import inspect
from models.base import engine

inspector = inspect(engine)
columns = inspector.get_columns('dishes')

print("Columns in dishes table:")
print("-" * 60)
for col in columns:
    print(f"  {col['name']:20} nullable={col['nullable']:5} type={col['type']}")
