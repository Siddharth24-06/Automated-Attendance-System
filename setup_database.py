import sqlite3

# Connect to the database (or create if it doesn't exist)
conn = sqlite3.connect("attendance.db")
cursor = conn.cursor()

# Create 'students' table
cursor.execute('''
CREATE TABLE IF NOT EXISTS students (
    roll_no TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    grade TEXT,
    branch TEXT
)
''')

# Create 'attendance' table
cursor.execute('''
CREATE TABLE IF NOT EXISTS attendance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    roll_no TEXT,
    timestamp TEXT,
    FOREIGN KEY (roll_no) REFERENCES students(roll_no)
)
''')

conn.commit()
conn.close()

print("Database setup complete! ✅")
