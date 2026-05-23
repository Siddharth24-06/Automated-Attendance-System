import tkinter as tk
from tkinter import messagebox
from datetime import datetime
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import sqlite3

# Time slot checking and attendance marking function (from time_slot.py)
def is_within_time_slot(start_time, end_time):
    now = datetime.now()
    return start_time <= now <= end_time

def mark_attendance(name):
    start_time_str = start_time_entry.get()
    end_time_str = end_time_entry.get()

    try:
        # Convert time strings to datetime objects
        start_time = datetime.strptime(start_time_str, "%H:%M")
        end_time = datetime.strptime(end_time_str, "%H:%M")

        # Check if current time is within the time slot
        if is_within_time_slot(start_time, end_time):
            # Call your existing attendance marking code here
            print(f"Attendance marked for {name} at {datetime.now().strftime('%H:%M:%S')}")
        else:
            messagebox.showwarning("Invalid Time", "You can only mark attendance within the set time slot.")
    except ValueError:
        messagebox.showerror("Invalid Input", "Please enter valid time in HH:MM format.")

# Email alert function (from email_alert.py)
def send_email(to_email, subject, body):
    from_email = "your_email@example.com"  # Replace with your email
    password = "your_email_password"  # Replace with your email password
    
    # Set up the server (use Gmail in this example)
    server = smtplib.SMTP("smtp.gmail.com", 587)
    server.starttls()
    server.login(from_email, password)
    
    msg = MIMEMultipart()
    msg["From"] = from_email
    msg["To"] = to_email
    msg["Subject"] = subject
    
    msg.attach(MIMEText(body, "plain"))
    
    # Send email
    server.sendmail(from_email, to_email, msg.as_string())
    server.quit()

def check_and_notify_absent(name, email):
    conn = sqlite3.connect("attendance.db")
    cursor = conn.cursor()
    
    # Check attendance for the given name
    cursor.execute("SELECT * FROM attendance WHERE name = ? ORDER BY timestamp DESC LIMIT 1", (name,))
    last_entry = cursor.fetchone()
    
    if not last_entry:
        # Send email if no attendance entry found
        subject = "Attendance Alert"
        body = f"Dear {name},\n\nYou were marked absent on {datetime.now().strftime('%Y-%m-%d')}.\n\nRegards,\nAttendance System"
        send_email(email, subject, body)
        print(f"Email sent to {name} ({email}) about absence.")
    
    conn.close()

# Tkinter GUI for input (attendance and time slot)
root = tk.Tk()
root.title("Set Attendance Time Slot")

tk.Label(root, text="Start Time (HH:MM)").pack(pady=5)
start_time_entry = tk.Entry(root)
start_time_entry.pack(pady=5)

tk.Label(root, text="End Time (HH:MM)").pack(pady=5)
end_time_entry = tk.Entry(root)
end_time_entry.pack(pady=5)

tk.Button(root, text="Mark Attendance", command=lambda: mark_attendance("John Doe")).pack(pady=10)

root.mainloop()
