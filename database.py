import sqlite3

# Define the database file name
DB_NAME = "finance.db"

def initialize_database():
    try:
        # Use a 'with' statement to ensure the connection is closed automatically
        with sqlite3.connect(DB_NAME) as conn:
            cursor = conn.cursor()

            # Users table
            cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL, -- Added NOT NULL constraint
                password TEXT NOT NULL          -- Added NOT NULL constraint
            )
            ''')

            # Transactions table
            cursor.execute('''
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL, -- Ensure a transaction always belongs to a user
                date TEXT NOT NULL,       -- Consider 'YYYY-MM-DD' format
                type TEXT NOT NULL,       -- e.g., 'income', 'expense'
                category TEXT NOT NULL,   -- e.g., 'groceries', 'salary', 'rent'
                amount REAL NOT NULL,
                description TEXT,         -- Description can be optional
                FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE -- Added ON DELETE CASCADE
            )
            ''')

            # Commit the changes to the database
            conn.commit()
        print(f"Database '{DB_NAME}' initialized successfully.")
    except sqlite3.Error as e:
        print(f"An error occurred during database initialization: {e}")

if __name__ == "__main__":
    initialize_database()