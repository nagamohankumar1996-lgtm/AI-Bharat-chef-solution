import requests
import json

# Use the running API to execute a database query
# We'll create a test endpoint or use existing database connection

print("Checking foreign keys via database query...")

# Alternative: directly check using psql if available
import subprocess

try:
    result = subprocess.run([
        'psql', 
        '-h', 'bharatchef-db.cpqmo4w6wbqo.ap-south-2.rds.amazonaws.com',
        '-U', 'bharatchef_admin',
        '-d', 'bharatchef',
        '-c', """
        SELECT tc.table_name, kcu.column_name, ccu.table_name, ccu.column_name
        FROM information_schema.table_constraints AS tc
        JOIN information_schema.key_column_usage AS kcu ON tc.constraint_name = kcu.constraint_name
        JOIN information_schema.constraint_column_usage AS ccu ON ccu.constraint_name = tc.constraint_name
        WHERE tc.constraint_type = 'FOREIGN KEY' AND tc.table_name IN ('videos', 'evaluations');
        """
    ], capture_output=True, text=True)
    
    print(result.stdout)
    if result.stderr:
        print("Error:", result.stderr)
except Exception as e:
    print(f"psql not available: {e}")
    print("\nLet's check the .env file location...")
