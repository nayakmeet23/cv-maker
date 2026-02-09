
import sqlite3
import sys
import os

# Adjust path if script is run from project root or scripts dir
DB_PATH = "data/cv_tailor.db"
if not os.path.exists(DB_PATH):
    # Try one level up if running from scripts/
    DB_PATH = "../data/cv_tailor.db"

if not os.path.exists(DB_PATH):
    print(f"Error: Database not found at {DB_PATH}")
    sys.exit(1)

print(f"--- Inspecting Database: {DB_PATH} ---\n")

try:
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Get all tables
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()

    print(f"Found {len(tables)} tables:")
    for t in tables:
        print(f" - {t[0]}")
    print("\n" + "="*40 + "\n")

    # Dump specific tables relevant to the user
    tables_to_inspect = ['users', 'profiles', 'experience', 'education']

    for table in tables_to_inspect:
        print(f"TABLE: {table.upper()}")
        print("-" * 20)
        
        try:
            # Get columns
            cursor = conn.execute(f'select * from {table}')
            names = list(map(lambda x: x[0], cursor.description))
            print(f"Columns: {names}")
            
            # Get rows
            cursor.execute(f"SELECT * FROM {table}")
            rows = cursor.fetchall()
            
            if not rows:
                print("(No data)")
            else:
                for row in rows:
                    print(row)
        except Exception as e:
            print(f"Could not read table {table}: {e}")
            
        print("\n")

except sqlite3.Error as e:
    print(f"SQLite error: {e}")
finally:
    if conn:
        conn.close()
