import sqlite3

db_path = "attendance.db"

# Connect to the database
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Check if the attendance table exists
cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='attendance';")
table_exists = cursor.fetchone()

if table_exists:
    print("✅ Attendance table exists.")

    # Fetch some records to verify storage
    cursor.execute("SELECT * FROM attendance LIMIT 5;")
    records = cursor.fetchall()

    if records:
        print("📋 Sample Attendance Records:")
        for record in records:
            print(record)
    else:
        print("ℹ️ No attendance records found.")
else:
    print("❌ Attendance table does not exist. Run the database setup again.")

# Close connection
conn.close()
