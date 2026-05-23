import cv2
import numpy as np
import os
import sqlite3
from datetime import datetime
import attendance_system

DB_PATH = "attendance.db"
FACE_DATA_PATH = "face_data"

# Load known faces and labels
def load_known_faces():
    known_encodings = []
    known_labels = []

    for roll_no in os.listdir(FACE_DATA_PATH):
        student_folder = os.path.join(FACE_DATA_PATH, roll_no)
        if os.path.isdir(student_folder):
            for file in os.listdir(student_folder):
                img_path = os.path.join(student_folder, file)
                image = attendance_system.load_image_file(img_path)
                encodings = attendance_system.face_encodings(image)

                if encodings:
                    known_encodings.append(encodings[0])
                    known_labels.append(roll_no)

    return known_encodings, known_labels

# Mark attendance in the database
def mark_attendance(roll_no):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Fetch student details
    cursor.execute("SELECT Name, Grade, Branch FROM students WHERE RollNo = ?", (roll_no,))
    student = cursor.fetchone()
    
    if student:
        name, grade, branch = student
        date = datetime.now().strftime("%Y-%m-%d")
        time = datetime.now().strftime("%H:%M:%S")

        # Avoid duplicate attendance entry
        cursor.execute("SELECT * FROM attendance WHERE RollNo = ? AND Date = ?", (roll_no, date))
        if not cursor.fetchone():
            cursor.execute("INSERT INTO attendance (RollNo, Name, Grade, Branch, Date, Time) VALUES (?, ?, ?, ?, ?, ?)",
                           (roll_no, name, grade, branch, date, time))
            conn.commit()
            print(f"Attendance marked for {name} (Roll No: {roll_no}) at {time}")

    conn.close()

# Real-time face recognition
def recognize_faces():
    known_encodings, known_labels = load_known_faces()

    cam = cv2.VideoCapture(0)
    while True:
        ret, frame = cam.read()
        if not ret:
            break

        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        face_locations = attendance_system.face_locations(rgb_frame)
        face_encodings = attendance_system.face_encodings(rgb_frame, face_locations)

        for face_encoding, (top, right, bottom, left) in zip(face_encodings, face_locations):
            matches = attendance_system.compare_faces(known_encodings, face_encoding, tolerance=0.5)
            name = "Unknown"

            if True in matches:
                matched_index = matches.index(True)
                roll_no = known_labels[matched_index]
                name = f"Roll No: {roll_no}"

                mark_attendance(roll_no)

            # Draw rectangle around face
            cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
            cv2.putText(frame, name, (left, top - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)

        cv2.imshow("Face Recognition", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cam.release()
    cv2.destroyAllWindows()

# Example usage
if __name__ == "__main__":
    recognize_faces()
