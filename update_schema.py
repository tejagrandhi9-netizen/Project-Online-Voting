import mysql.connector
from mysql.connector import Error

def add_symbol_column():
    try:
        conn = mysql.connector.connect(
            host='localhost',
            user='root',
            password='root',
            database='votingapp'
        )
        if conn.is_connected():
            cursor = conn.cursor()
            print("Adding 'symbol' column to candidates table...")
            try:
                cursor.execute("ALTER TABLE candidates ADD COLUMN symbol VARCHAR(50)")
                print("Column 'symbol' added successfully.")
            except Error as e:
                # Error 1060 is "Duplicate column name"
                if e.errno == 1060:
                    print("Column 'symbol' already exists.")
                else:
                    print(f"Error adding column: {e}")
            
            conn.commit()
            cursor.close()
            conn.close()
    except Error as e:
        print(f"Connection Error: {e}")

if __name__ == '__main__':
    add_symbol_column()
