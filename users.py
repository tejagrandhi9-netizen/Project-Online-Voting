import mysql.connector
from database import get_db_connection
from werkzeug.security import generate_password_hash, check_password_hash

# Global variable to store current logged in user
current_user = None

class User:
    def __init__(self, id, username, role, full_name=None, email=None):
        self.id = id
        self.username = username
        self.role = role
        self.full_name = full_name
        self.email = email

    def __str__(self):
        return f"User(id={self.id}, username='{self.username}', role='{self.role}')"

def get_current_user():
    return current_user

def register_user():
    print("\n--- Register User ---")
    username = input("Username: ")
    # Using input instead of getpass for better compatibility in simple terminals
    password = input("Password: ")
    confirm_password = input("Confirm Password: ")
    
    if password != confirm_password:
        print("Error: Passwords do not match.")
        return

    full_name = input("Full Name: ")
    email = input("Email: ")
    
    print("Select Role: 1. Voter, 2. Candidate")
    role_choice = input("Choice (1/2): ")
    role = 'voter'
    if role_choice == '2':
        role = 'candidate'

    hashed_password = generate_password_hash(password)

    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor()
            # Check if username exists
            cursor.execute("SELECT id FROM users WHERE username = %s", (username,))
            if cursor.fetchone():
                print("Error: Username already exists.")
                return

            cursor.execute(
                "INSERT INTO users (username, password, role, full_name, email) VALUES (%s, %s, %s, %s, %s)",
                (username, hashed_password, role, full_name, email)
            )
            user_id = cursor.lastrowid
            
            if role == 'candidate':
                print("--- Candidate Details ---")
                position = input("Position (e.g. President): ")
                party = input("Party: ")
                bio = input("Bio: ")
                symbol = input("Symbol (Optional): ")
                cursor.execute(
                    "INSERT INTO candidates (user_id, position, party, bio, symbol) VALUES (%s, %s, %s, %s, %s)",
                    (user_id, position, party, bio, symbol)
                )

            conn.commit()
            print("Registration successful! You can now login.")
        except mysql.connector.Error as e:
            print(f"Error during registration: {e}")
            print("Please try again.")
        finally:
            if conn.is_connected():
                cursor.close()
                conn.close()
    else:
        print("Database connection failed.")

def login_user():
    global current_user
    print("\n--- Login ---")
    username = input("Username: ")
    password = input("Password: ")

    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
            user_data = cursor.fetchone()
            
            if user_data and check_password_hash(user_data['password'], password):
                current_user = User(
                    id=user_data['id'],
                    username=user_data['username'],
                    role=user_data['role'],
                    full_name=user_data['full_name'],
                    email=user_data['email']
                )
                print(f"Login successful! Welcome, {current_user.full_name or current_user.username}.")
                print(f"Role: {current_user.role}")
            else:
                print("Invalid username or password.")
        except mysql.connector.Error as e:
            print(f"Error during login: {e}")
        finally:
            if conn.is_connected():
                cursor.close()
                conn.close()
    else:
        print("Database connection failed.")
