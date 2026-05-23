import cv2
import os
import sqlite3

# Connect to the database
conn = sqlite3.connect("attendance.db")
cursor = conn.cursor()

# Load the face detector
face_cascade = cv2.CascadeClassifier("haarcascade_frontalface_default.xml")

# Get student details
roll_no = input("Enter Student Roll No: ")
name = input("Enter Student Name: ")

# Check if student exists in database
cursor.execute("SELECT * FROM students WHERE roll_no = ?", (roll_no,))
student = cursor.fetchone()

if student is None:
    print("ℹ️ Student not found. Adding to the database...")
    cursor.execute("INSERT INTO students (roll_no, name, grade, branch) VALUES (?, ?, ?, ?)", 
                   (roll_no, name, "Unknown", "Unknown"))
    conn.commit()
    print("✅ Student added successfully!")

# Create dataset folder if not exists
dataset_path = os.path.join("dataset", roll_no)

if not os.path.exists(dataset_path):
    os.makedirs(dataset_path)
    print(f"📁 Created dataset folder: {dataset_path}")

# Open webcam
cap = cv2.VideoCapture(0)
count = 0

print("📷 Capturing faces... Press 'Esc' to stop.")

while True:
    ret, frame = cap.read()
    if not ret:
        print("❌ Failed to capture image.")
        break

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, 1.3, 5)

    for (x, y, w, h) in faces:
        count += 1
        face_img = gray[y:y+h, x:x+w]
        face_filename = os.path.join(dataset_path, f"{count}.jpg")
        cv2.imwrite(face_filename, face_img)
        cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)

    cv2.imshow("Face Capture", frame)

    if cv2.waitKey(1) == 27 or count >= 50:  # Stop when 'Esc' is pressed or 50 images are taken
        break

cap.release()
cv2.destroyAllWindows()

print(f"✅ Face images saved for {name}!")

conn.close()
