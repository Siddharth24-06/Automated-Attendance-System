# attendance.py

import cv2
import sqlite3
import smtplib
import pickle
from datetime import datetime
from attendance_utils import mark_attendance, send_email_alert, init_db, is_within_time_slot

# Initialize the database
init_db()

# Face recognition and attendance marking logic
# Assuming that your existing face recognition model is set up here

# Main loop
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

        # Only mark attendance if the current time is within the allowed time slot
        if is_within_time_slot() and name != "Unknown" and name not in recognized_names:
            mark_attendance(name, True)  # Mark as present
            recognized_names.add(name)  # Prevent logging the same name repeatedly

        if name != "Unknown" and not is_within_time_slot():
            mark_attendance(name, False)  # Mark as absent if outside time slot

        cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
        cv2.putText(frame, name, (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

    cv2.imshow("Face Recognition", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
