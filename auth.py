import sqlite3
import hashlib

# Assuming DB_NAME is defined in database.py or you define it here
# For now, let's define it here for this file to be self-contained
DB_NAME = "finance.db"

# Hash password for security
def hash_password(password):
    # For a real-world app, consider using libraries like bcrypt or scrypt
    # hashlib.sha256 is a basic hashing method.
    return hashlib.sha256(password.encode()).hexdigest()

# Register new user
def register_user(username, password):
    hashed_password = hash_password(password)
    try:
        with sqlite3.connect(DB_NAME) as conn:
            cursor = conn.cursor()
            cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, hashed_password))
            conn.commit()
            print(f"User '{username}' registered successfully!")
            return True
    except sqlite3.IntegrityError:
        print(f"Registration failed: Username '{username}' already exists!")
        return False
    except sqlite3.Error as e:
        print(f"An error occurred during registration: {e}")
        return False

# Login existing user
def login_user(username, password):
    hashed_password = hash_password(password)
    try:
        with sqlite3.connect(DB_NAME) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id FROM users WHERE username=? AND password=?", (username, hashed_password))
            user_id = cursor.fetchone() # Fetchone returns (id,) or None
            
            if user_id:
                print(f"Login successful! Welcome, {username}!")
                return user_id[0]  # Return the user_id (the first element of the tuple)
            else:
                print("Login failed: Invalid username or password.")
                return None
    except sqlite3.Error as e:
        print(f"An error occurred during login: {e}")
        return None

# Example usage
if __name__ == "__main__":
    print("\n--- User Authentication System ---")
    while True:
        print("\nOptions:")
        print("1. Register a new user")
        print("2. Login with existing user")
        print("3. Exit")
        choice = input("Enter your choice (1/2/3): ").strip()

        if choice == "1":
            uname = input("Enter desired username: ").strip()
            pwd = input("Enter password: ").strip()
            if uname and pwd: # Basic check for empty inputs
                register_user(uname, pwd)
            else:
                print("Username and password cannot be empty.")
        elif choice == "2":
            uname = input("Enter username: ").strip()
            pwd = input("Enter password: ").strip()
            if uname and pwd:
                logged_in_user_id = login_user(uname, pwd)
                if logged_in_user_id:
                    print(f"You are logged in with user ID: {logged_in_user_id}")
                # Else, login_user already printed an error message
            else:
                print("Username and password cannot be empty.")
        elif choice == "3":
            print("Exiting authentication system. Goodbye!")
            break
        else:
            print("Invalid choice. Please enter 1, 2, or 3.")