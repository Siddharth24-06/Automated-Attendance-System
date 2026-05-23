import sqlite3

DB_FILE = "attendance.db"

# Connect to SQLite
conn = sqlite3.connect(DB_FILE)
c = conn.cursor()

# Recreate the attendance table with the correct structure
c.execute("DROP TABLE IF EXISTS attendance")  # Ensure old incorrect table is removed
c.execute('''
    CREATE TABLE attendance (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        timestamp DATETIME NOT NULL
    )
''')

conn.commit()
conn.close()

print("✅ Attendance database and table created successfully!")
