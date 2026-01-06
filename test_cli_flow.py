import unittest
from unittest.mock import patch, MagicMock
from users import register_user, login_user, get_current_user, User
from votes import VotingSystem
import sys
import io

# Mock database connection to avoid messing with real DB or needing it to be running for this unit test logic check
# However, to test integration we might want real DB. 
# Given we want to verify the *code* I wrote works, mocking is safer and faster for now to verify logic flow.
# If connection fails, it just prints error, which is fine.

class TestCLIFlow(unittest.TestCase):
    
    @patch('users.input')
    @patch('users.print')
    @patch('users.get_db_connection')
    def test_register_user_voter(self, mock_db, mock_print, mock_input):
        # Setup mock DB
        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_db.return_value = mock_conn
        mock_conn.cursor.return_value = mock_cursor
        
        # Mock cursor for username check (returning None means username doesn't exist)
        mock_cursor.fetchone.return_value = None
        
        # Inputs: username, password, confirm, name, email, role choice (1=voter)
        mock_input.side_effect = ['testuser', 'password123', 'password123', 'Test User', 'test@example.com', '1']
        
        register_user()
        
        # Verify insert called
        self.assertTrue(mock_cursor.execute.called)
        # Check if insert user query was called
        args, _ = mock_cursor.execute.call_args
        self.assertIn("INSERT INTO users", args[0])
        self.assertIn('voter', args[1])

    @patch('users.input')
    @patch('users.print')
    @patch('users.get_db_connection')
    def test_login_user(self, mock_db, mock_print, mock_input):
        # Setup mock DB
        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_db.return_value = mock_conn
        mock_conn.cursor.return_value = mock_cursor
        
        # Mock user data return
        # Need hashed password to match
        from werkzeug.security import generate_password_hash
        hashed = generate_password_hash('password123')
        
        mock_cursor.fetchone.return_value = {
            'id': 1, 'username': 'testuser', 'password': hashed, 
            'role': 'voter', 'full_name': 'Test User', 'email': 'test@example.com'
        }
        
        mock_input.side_effect = ['testuser', 'password123']
        
        login_user()
        
        user = get_current_user()
        self.assertIsNotNone(user)
        self.assertEqual(user.username, 'testuser')

    @patch('votes.input')
    @patch('votes.print')
    @patch('users.get_current_user') # We need to mock this since it's imported in votes
    @patch('votes.get_db_connection')
    def test_vote_flow(self, mock_db, mock_get_current_user, mock_print, mock_input):
        # Setup Login State
        user = User(1, 'testuser', 'voter')
        mock_get_current_user.return_value = user
        
        # Setup DB
        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_db.return_value = mock_conn
        mock_conn.cursor.return_value = mock_cursor
        
        # 1. Check if voted -> None
        # 2. Get candidates -> List
        mock_cursor.fetchone.return_value = None # Not voted yet
        
        mock_cursor.fetchall.return_value = [
            {'id': 101, 'full_name': 'Candidate A', 'party': 'Party A', 'symbol': 'Symbol A'},
            {'id': 102, 'full_name': 'Candidate B', 'party': 'Party B', 'symbol': 'Symbol B'}
        ]
        
        # Input choice
        mock_input.side_effect = ['101']
        
        vs = VotingSystem()
        vs.vote()
        
        # Verify insert vote
        # Use any assertion on call_args_list to find the insert
        found_insert = False
        for call in mock_cursor.execute.call_args_list:
            if "INSERT INTO votes" in call[0][0]:
                found_insert = True
                self.assertEqual(call[0][1][1], 101) # Candidate ID
                break
        self.assertTrue(found_insert, "Vote insertion not found")

if __name__ == '__main__':
    unittest.main()
