import mysql.connector
from mysql.connector import Error

def view_data():
    try:
        conn = mysql.connector.connect(
            host='localhost',
            user='root',
            password='root',
            database='votingapp'
        )
        if conn.is_connected():
            cursor = conn.cursor(dictionary=True)

            print("\n=== USERS TABLE ===")
            cursor.execute("SELECT * FROM users")
            users = cursor.fetchall()
            if not users:
                print("No users found.")
            for user in users:
                print(user)

            print("\n=== CANDIDATES TABLE ===")
            cursor.execute("SELECT * FROM candidates")
            candidates = cursor.fetchall()
            if not candidates:
                print("No candidates found.")
            for candidate in candidates:
                print(candidate)

            print("\n=== VOTES TABLE ===")
            cursor.execute("SELECT * FROM votes")
            votes = cursor.fetchall()
            if not votes:
                print("No votes cast yet.")
            for vote in votes:
                print(vote)

            cursor.close()
            conn.close()
    except Error as e:
        print(f"Error: {e}")

if __name__ == '__main__':
    view_data()
