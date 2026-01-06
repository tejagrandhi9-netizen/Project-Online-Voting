from users import register_user, login_user, get_current_user
from votes import VotingSystem

def main():
    voting_system = VotingSystem()
    while True:
        current_user = get_current_user()
        user_status = f" (Logged in as: {current_user.username})" if current_user else " (Not Logged In)"
        
        print("\n=== Online Voting System ===")
        print(f"Status: {user_status}")
        print("1. Register")
        print("2. Login")
        print("3. Vote")
        print("4. View Results")
        print("5. Exit")
        
        choice = input("Enter your choice: ")
        
        if choice == "1":
            try:
                register_user()
            except Exception as e:
                print(f"An error occurred during registration: {e}")
        elif choice == "2":
            try:
                login_user()
            except Exception as e:
                 print(f"An error occurred during login: {e}")
        elif choice == "3":
            try:
                voting_system.vote()
            except Exception as e:
                 print(f"An error occurred during voting: {e}")
        elif choice == "4":
            try:
                voting_system.view_results()
            except Exception as e:
                 print(f"An error occurred accessing results: {e}")
        elif choice == "5":
            print("Exiting the system.")
            break
        else:
            print("Invalid Choice Please try again.")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nExiting...")
