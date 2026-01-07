import sqlite3
import os

DATABASE = "taskmanager.db"
SCHEMA = "schema.sql"


def init_db():
    # Check if database already exists
    db_exists = os.path.exists(DATABASE)

    if db_exists:
        response = input(f"Database '{DATABASE}' already exists. Overwrite? (y/N): ")
        if response.lower() != 'y':
            print("Aborted. Database unchanged.")
            return

        # Remove existing database
        os.remove(DATABASE)
        print(f"Removed existing database: {DATABASE}")

    # Connect to database (creates file if it doesn't exist)
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    # Read and execute schema
    with open(SCHEMA, 'r') as f:
        schema_sql = f.read()

    cursor.executescript(schema_sql)
    conn.commit()

    print(f"Database '{DATABASE}' created successfully!")
    print(f"Tables created from '{SCHEMA}':")

    # List created tables
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name;")
    tables = cursor.fetchall()
    for table in tables:
        print(f"  - {table[0]}")

    conn.close()


if __name__ == "__main__":
    init_db()

