import sqlite3

# Database file
DB_FILE = "attendance.db"

def init_time_slots():
    """Initialize the time slots table in the database if not exists."""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS time_slots (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    start_time TEXT,
                    end_time TEXT)''')
    conn.commit()
    conn.close()

def add_time_slot(start_time, end_time):
    """Add a new time slot to the database."""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("INSERT INTO time_slots (start_time, end_time) VALUES (?, ?)", (start_time, end_time))
    conn.commit()
    conn.close()

def get_time_slots():
    """Fetch all time slots from the database."""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT id, start_time, end_time FROM time_slots")
    slots = c.fetchall()
    conn.close()
    return slots