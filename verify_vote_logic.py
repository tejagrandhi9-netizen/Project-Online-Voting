from app import app, get_db_connection

def verify():
    # Ensure database connection works
    conn = get_db_connection()
    if not conn:
        print("DB Connection failed")
        return

    # Get a candidate ID
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM candidates LIMIT 1")
    res = cursor.fetchone()
    if not res:
        print("No candidates found, cannot test voting.")
        return
    candidate_id = res[0]
    cursor.close()
    conn.close()

    with app.test_client() as client:
        # 1. Register unique user
        import random
        rnd = random.randint(1000, 9999)
        username = f'testvoter_{rnd}'
        
        print(f"Registering {username}...")
        resp = client.post('/register', data={
            'username': username,
            'password': 'password',
            'full_name': 'Test Voter',
            'role': 'voter',
            'email': f'{username}@example.com'
        }, follow_redirects=True)
        
        # 2. Login
        print("Logging in...")
        resp = client.post('/login', data={'username': username, 'password': 'password'}, follow_redirects=True)
        if b'Login successful' not in resp.data and b'Voter Dashboard' not in resp.data:
            print("Login failed")
            # print(resp.data) # Debug
        
        # 3. Check Dashboard BEFORE voting
        print("Checking pre-vote dashboard...")
        resp = client.get('/voter')
        if b'Cast Your Vote' not in resp.data:
            print("FAILED: 'Cast Your Vote' not found on dashboard")
        if b'onsubmit="return confirm' not in resp.data:
            print("FAILED: Confirmation dialog logic not found")
            
        # 4. Vote
        print(f"Voting for candidate {candidate_id}...")
        resp = client.post('/voter', data={'candidate': candidate_id}, follow_redirects=True)
        
        # 5. Check Dashboard AFTER voting
        print("Checking post-vote dashboard...")
        resp = client.get('/voter')
        
        if b'Vote Recorded Successfully' in resp.data:
            print("SUCCESS: 'Vote Recorded Successfully' message found.")
        else:
            print("FAILED: 'Vote Recorded Successfully' message NOT found.")
            
        if b'Cast Your Vote' in resp.data:
             # Wait, "Cast Your Vote" is in the else block? 
             # No, simple check: string "Cast Your Vote" is in the 'else' block of has_voted.
             # So if I voted, it should NOT be there.
            print("FAILED: Voting form still visible after voting.")
        else:
            print("SUCCESS: Voting form hidden.")

if __name__ == '__main__':
    verify()
