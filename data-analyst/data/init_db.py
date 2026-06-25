# init_db.py
import sqlite3

# Connect to SQLite (will create the file if it doesn't exist)
conn = sqlite3.connect('example.db')
cursor = conn.cursor()

# Create table
cursor.execute('''
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT NOT NULL,
    age INTEGER
)
''')

# Insert sample data
cursor.executemany('''
INSERT INTO users (name, email, age) VALUES (?, ?, ?)
''', [
    ("Alice", "alice@example.com", 30),
    ("Bob", "bob@example.com", 24),
    ("Charlie", "charlie@example.com", 29),
    ("Diana", "diana@example.com", 33),
    ("Eve", "eve@example.com", 27),
])

# Commit and close
conn.commit()
conn.close()
print("Database initialized with sample data.")
