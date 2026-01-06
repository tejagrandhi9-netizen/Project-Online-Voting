import mysql.connector
from database import get_db_connection

def fix_schema():
    conn = get_db_connection()
    if not conn:
        print("Failed to connect to database.")
        return

    try:
        cursor = conn.cursor()
        print("Checking for missing columns in 'users' table...")
        
        # Add phone_number if missing
        try:
            cursor.execute("ALTER TABLE users ADD COLUMN phone_number VARCHAR(20)")
            print("Added 'phone_number' column.")
        except mysql.connector.Error as e:
            if e.errno == 1060:
                print("'phone_number' column already exists.")
            else:
                raise

        # Add is_verified if missing
        try:
            cursor.execute("ALTER TABLE users ADD COLUMN is_verified BOOLEAN DEFAULT FALSE")
            print("Added 'is_verified' column.")
        except mysql.connector.Error as e:
            if e.errno == 1060:
                print("'is_verified' column already exists.")
            else:
                raise

        conn.commit()
        print("Schema update complete.")
    except Exception as e:
        print(f"Error updating schema: {e}")
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    fix_schema()
