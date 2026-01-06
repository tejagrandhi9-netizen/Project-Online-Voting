import mysql.connector
from database import get_db_connection
from users import get_current_user

class VotingSystem:
    def vote(self):
        user = get_current_user()
        if not user:
            print("Error: You must be logged in to vote.")
            return

        if user.role != 'voter':
             print("Error: Only registered voters can cast votes.")
             return

        conn = get_db_connection()
        if not conn:
            print("Database connection failed.")
            return

        try:
            cursor = conn.cursor(dictionary=True)
            
            # Check if already voted for President
            cursor.execute("SELECT id FROM votes WHERE voter_id = %s AND position = 'President'", (user.id,))
            if cursor.fetchone():
                print("Error: You have already voted for this position (President).")
                return

            print("\n--- Candidates for President ---")
            cursor.execute("""
                SELECT u.full_name, c.id, c.party, c.symbol 
                FROM candidates c 
                JOIN users u ON c.user_id = u.id
                WHERE c.position = 'President'
            """) 
            
            candidates = cursor.fetchall()
            if not candidates:
                print("No candidates found.")
                return

            print(f"{'ID':<5} | {'Name':<20} | {'Party':<15} | {'Symbol':<10}")
            print("-" * 56)
            for c in candidates:
                print(f"{c['id']:<5} | {c['full_name']:<20} | {c['party']:<15} | {c['symbol'] or 'N/A':<10}")

            try:
                choice = int(input("\nEnter Candidate ID to vote for: "))
            except ValueError:
                print("Invalid input. Please enter a number.")
                return

            # Verify candidate exists
            valid_ids = [c['id'] for c in candidates]
            if choice not in valid_ids:
                print("Invalid Candidate ID.")
                return

            cursor.execute(
                "INSERT INTO votes (voter_id, candidate_id, position) VALUES (%s, %s, %s)",
                (user.id, choice, 'President')
            )
            conn.commit()
            print("Vote cast successfully!")

        except mysql.connector.Error as e:
            print(f"Error processing vote: {e}")
        finally:
            if conn.is_connected():
                cursor.close()
                conn.close()

    def view_results(self):
        print("\n--- Election Results (President) ---")
        conn = get_db_connection()
        if not conn:
             print("Database connection failed.")
             return

        try:
            cursor = conn.cursor(dictionary=True)
            # Left join to show candidates even with 0 votes
            cursor.execute("""
                SELECT u.full_name, c.party, count(v.id) as vote_count
                FROM candidates c
                JOIN users u ON c.user_id = u.id
                LEFT JOIN votes v ON c.id = v.candidate_id
                WHERE c.position = 'President'
                GROUP BY c.id
                ORDER BY vote_count DESC
            """)
            results = cursor.fetchall()
            
            if not results:
                 print("No candidates or results found.")
            
            print(f"{'Candidate':<20} | {'Party':<15} | {'Votes':<5}")
            print("-" * 46)
            for r in results:
                print(f"{r['full_name']:<20} | {r['party']:<15} | {r['vote_count']:<5}")
                
        except mysql.connector.Error as e:
            print(f"Error fetching results: {e}")
        finally:
            if conn.is_connected():
                cursor.close()
                conn.close()
