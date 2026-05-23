import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox
import csv

DB_FILE = "attendance.db"

def fetch_attendance():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT id, name, timestamp FROM attendance")  # Assuming 'name' column holds Roll No
    records = c.fetchall()
    conn.close()
    return records

def export_to_csv():
    records = fetch_attendance()
    with open("attendance_records.csv", "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["ID", "Roll No", "Timestamp"])  # Updated header
        writer.writerows(records)
    status_var.set("✅ Exported attendance_records.csv")
    messagebox.showinfo("Export Successful", "Attendance exported successfully!")

def load_data(records):
    for row in tree.get_children():
        tree.delete(row)
    for record in records:
        tree.insert("", "end", values=record)

def search_data(*_):
    keyword = search_var.get().lower()
    filtered = [record for record in fetch_attendance() if keyword in record[1].lower()]
    load_data(filtered)
    status_var.set(f"🔍 Found {len(filtered)} record(s) matching '{keyword}'")

def refresh_data():
    search_var.set("")
    load_data(fetch_attendance())
    status_var.set("🔄 Data refreshed")

def toggle_theme():
    if style.theme_use() == "default":
        style.theme_use("clam")
        root.configure(bg="#2d2d2d")
        status_bar.configure(background="#444", foreground="white")
        tree_frame.configure(bg="#2d2d2d")
        search_frame.configure(bg="#2d2d2d")
        title_label.configure(bg="#2d2d2d", fg="white")
    else:
        style.theme_use("default")
        root.configure(bg="#f2f2f2")
        status_bar.configure(background="#e0e0e0", foreground="black")
        tree_frame.configure(bg="#f2f2f2")
        search_frame.configure(bg="#f2f2f2")
        title_label.configure(bg="#f2f2f2", fg="#333")

# ------------------------ GUI SETUP ------------------------
root = tk.Tk()
root.title("🚀 Advanced Attendance Viewer")
root.geometry("900x600")
root.configure(bg="#f2f2f2")
root.minsize(700, 500)

style = ttk.Style(root)
style.theme_use("default")
style.configure("Treeview",
                font=("Segoe UI", 11),
                rowheight=28,
                background="white",
                fieldbackground="white")
style.configure("Treeview.Heading", font=("Segoe UI", 11, "bold"))
style.map("Treeview", background=[('selected', '#cce6ff')])
style.layout("Treeview", [('Treeview.treearea', {'sticky': 'nswe'})])  # No borders

# Zebra striping
style.map("Treeview", background=[('selected', '#add8e6')])
tree_tag_style = {"odd": "#ffffff", "even": "#f0f0ff"}

# ------------------------ Title ------------------------
title_label = tk.Label(root, text="🧾 Attendance Dashboard", font=("Arial", 22, "bold"), bg="#f2f2f2", fg="#333")
title_label.pack(pady=15)

# ------------------------ Search Bar ------------------------
search_frame = tk.Frame(root, bg="#f2f2f2")
search_frame.pack()

search_var = tk.StringVar()
search_entry = ttk.Entry(search_frame, textvariable=search_var, width=40, font=("Segoe UI", 11))
search_entry.grid(row=0, column=0, padx=10)
search_entry.insert(0, "Search by roll number...")  # Updated placeholder

def on_entry_click(event):
    if search_entry.get() == "Search by roll number...":
        search_entry.delete(0, "end")

search_entry.bind("<FocusIn>", on_entry_click)
search_entry.bind("<KeyRelease>", search_data)

ttk.Button(search_frame, text="🔍 Search", command=search_data).grid(row=0, column=1, padx=5)
ttk.Button(search_frame, text="🔄 Refresh", command=refresh_data).grid(row=0, column=2, padx=5)
ttk.Button(search_frame, text="🌙 Toggle Theme", command=toggle_theme).grid(row=0, column=3, padx=5)

# ------------------------ Treeview ------------------------
tree_frame = tk.Frame(root, bg="#f2f2f2")
tree_frame.pack(pady=15, fill="both", expand=True)

scrollbar_y = ttk.Scrollbar(tree_frame, orient="vertical")
scrollbar_x = ttk.Scrollbar(tree_frame, orient="horizontal")

tree = ttk.Treeview(tree_frame, columns=("ID", "Roll No", "Timestamp"), show="headings",
                    yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)
scrollbar_y.config(command=tree.yview)
scrollbar_x.config(command=tree.xview)

tree.heading("ID", text="ID")
tree.heading("Roll No", text="Roll No")  # Changed from "Name"
tree.heading("Timestamp", text="Timestamp")
tree.column("ID", width=80, anchor="center")
tree.column("Roll No", width=250, anchor="center")  # Updated column name
tree.column("Timestamp", width=220, anchor="center")

tree.pack(side="left", fill="both", expand=True)
scrollbar_y.pack(side="right", fill="y")
scrollbar_x.pack(side="bottom", fill="x")

# ------------------------ Load Data ------------------------
def styled_load(records):
    tree.tag_configure("odd", background=tree_tag_style["odd"])
    tree.tag_configure("even", background=tree_tag_style["even"])
    for i, row in enumerate(tree.get_children()):
        tree.delete(row)
    for i, record in enumerate(records):
        tag = "even" if i % 2 == 0 else "odd"
        tree.insert("", "end", values=record, tags=(tag,))

styled_load(fetch_attendance())

# ------------------------ Export Button ------------------------
ttk.Button(root, text="📁 Export to CSV", command=export_to_csv).pack(pady=10)

# ------------------------ Status Bar ------------------------
status_var = tk.StringVar()
status_var.set("Ready")
status_bar = tk.Label(root, textvariable=status_var, font=("Segoe UI", 10),
                      relief="sunken", anchor="w", bg="#e0e0e0")
status_bar.pack(side="bottom", fill="x")

root.mainloop()
