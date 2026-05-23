import cv2
import numpy as np
import pickle
import sqlite3
from datetime import datetime, timedelta

# Database setup
DB_FILE = "attendance.db"

def init_db():
    """Initialize the SQLite database and create attendance table if not exists."""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS attendance (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT,
                    timestamp DATETIME)''')
    conn.commit()
    conn.close()

def mark_attendance(name):
    """Insert attendance into the database, avoiding duplicate logs within 5 minutes."""
    if name == "Unknown":  # Avoid logging unrecognized faces
        return

    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    
    # Get the last recorded time for the same person
    c.execute("SELECT timestamp FROM attendance WHERE name = ? ORDER BY timestamp DESC LIMIT 1", (name,))
    last_entry = c.fetchone()
    
    now = datetime.now()
    
    if last_entry:
        last_time = datetime.strptime(last_entry[0], "%Y-%m-%d %H:%M:%S")
        if now - last_time < timedelta(minutes=5):  # Avoid duplicate logging within 5 mins
            conn.close()
            return

    # Insert new attendance record
    c.execute("INSERT INTO attendance (name, timestamp) VALUES (?, ?)", (name, now.strftime("%Y-%m-%d %H:%M:%S")))
    conn.commit()
    conn.close()
    print(f"✅ Attendance Marked: {name} at {now.strftime('%H:%M:%S')}")

# Initialize the database
init_db()

# Load model files
trainer_file = "trainer.yml"
label_map_file = "label_map.pkl"

print("⏳ Loading trained model...")
try:
    recognizer = cv2.face.LBPHFaceRecognizer_create()
    recognizer.read(trainer_file)

    with open(label_map_file, "rb") as f:
        label_map = pickle.load(f)

    label_map_inv = {v: k for k, v in label_map.items()}
    
    print("✅ Model loaded successfully!")
except FileNotFoundError:
    print("❌ Error: Model or label map file not found! Train the model first.")
    exit()

# Load face detector
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")

# Start webcam
cap = cv2.VideoCapture(0)
if not cap.isOpened():
    print("❌ Error: Could not access webcam!")
    exit()

recognized_names = set()  # Keep track of names to reduce duplicate logging

while True:
    ret, frame = cap.read()
    if not ret:
        print("❌ Error: Failed to capture frame!")
        break

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, 1.3, 5)

    for (x, y, w, h) in faces:
        roi_gray = gray[y:y+h, x:x+w]
        label, _ = recognizer.predict(roi_gray)
        name = label_map_inv.get(label, "Unknown")

        if name != "Unknown" and name not in recognized_names:
            mark_attendance(name)
            recognized_names.add(name)  # Prevent logging the same name repeatedly

        cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
        cv2.putText(frame, name, (x, y-10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

    cv2.imshow("Face Recognition", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
print("🔴 Face recognition stopped.")
