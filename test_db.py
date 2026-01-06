import mysql.connector
from mysql.connector import Error

def test_connection():
    print("--- START TEST ---")
    # Try connecting WITHOUT database to check credentials
    try:
        print("1. Testing Credentials (no DB)...")
        conn = mysql.connector.connect(host='localhost', user='root', password='root')
        if conn.is_connected():
            print("   SUCCESS! Password is correct.")
            conn.close()
    except Error as e:
        print(f"   FAILED! Error: {e}")
        # If it's not a password error but something else, we prefer to continue?
        # No, usually this blocks everything.
        return

    # Try connecting WITH database
    try:
        print("2. Testing Database Selection...")
        conn = mysql.connector.connect(host='localhost', user='root', password='root', database='votingapp')
        if conn.is_connected():
            print("   SUCCESS! Connected to votingapp.")
            conn.close()
    except Error as e:
        print(f"   FAILED! Error: {e}")
    print("--- END TEST ---")

if __name__ == '__main__':
    test_connection()
