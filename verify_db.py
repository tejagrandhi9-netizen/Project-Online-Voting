import mysql.connector

def verify():
    try:
        conn = mysql.connector.connect(
            host='localhost', user='root', password='root', database='votingapp'
        )
        cursor = conn.cursor(dictionary=True)
        
        print("\n--- Current Candidates ---")
        query = """
            SELECT u.full_name, c.party, c.symbol
            FROM candidates c 
            JOIN users u ON c.user_id = u.id
        """
        cursor.execute(query)
        for row in cursor:
            print(f"{row['full_name']} ({row['party']}) - {row['symbol']}")
            
        conn.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    verify()
