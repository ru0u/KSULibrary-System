import tkinter as tk #to build gui
from tkinter import messagebox #popups
import re #input format validation
import hashlib #hash before saving
import sqlite3 #connects to db

class signUpWindow:
    def __init__(self, mainWindow):
        self.mainWindow = mainWindow
        mainWindow.title("KSU Library - Sign up")
        mainWindow.configure(bg="Light blue")
        self.frame = tk.Frame(mainWindow, bg="dark blue")

        # Entry fields
        self.fName = tk.Entry(mainWindow)
        self.lName = tk.Entry(mainWindow)
        self.studentID = tk.Entry(mainWindow)
        self.password = tk.Entry(mainWindow, show='*')
        self.email = tk.Entry(mainWindow)
        self.phone = tk.Entry(mainWindow)

        labels = [
            "First Name", "Last Name", "Student ID (9 digits)",
            "Password (min 6 chars)", "Email (xxx@student.ksu.edu.sa)",
            "Phone (05XXXXXXXX)"
        ]
        entries = [self.fName, self.lName, self.studentID, self.password, self.email, self.phone]

        for i, label in enumerate(labels):
            tk.Label(mainWindow, text=label).grid(row=i, column=0, sticky='w', padx=10, pady=5)
            entries[i].grid(row=i, column=1, padx=10, pady=5)

        # Buttons
        tk.Button(mainWindow, text="Submit", command=self.submit).grid(row=6, column=0, pady=10)
        tk.Button(mainWindow, text="Login", command=self.goto_login).grid(row=6, column=1, pady=10)

    def submit(self):
        sid = self.studentID.get()
        pwd = self.password.get()
        email = self.email.get()
        phone = self.phone.get()

        if not (sid.isdigit() and len(sid) == 9):
            messagebox.showerror("Error!", "Student ID must be 9 digits.")
            return
        if len(pwd) < 6:
            messagebox.showerror("Error!", "Password must be at least 6 characters.")
            return
        if not re.match(r"^\w+@student\.ksu\.edu\.sa$", email):
            messagebox.showerror("Error", "Email must be in format: xxxx@student.ksu.edu.sa")
            return
        if not re.match(r"^05\d{8}$", phone):
            messagebox.showerror("Error", "Phone must start with 05 and be 10 digits.")
            return

        hashed_pwd = hashlib.sha256(pwd.encode()).hexdigest()

        try:
            conn = sqlite3.connect("ksulibrary.db")
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    first_name TEXT, last_name TEXT, student_id TEXT UNIQUE,
                    password_hash TEXT, email TEXT, phone TEXT
                )
            """) # if the able doesbt exist create
            cursor.execute("SELECT * FROM users WHERE student_id=?", (sid,))
            if cursor.fetchone():
                messagebox.showerror("Error", "Student already registered.")
            else:
                cursor.execute("INSERT INTO users VALUES (?, ?, ?, ?, ?, ?)",
                               (self.fName.get(), self.lName.get(), sid, hashed_pwd, email, phone))
                conn.commit()
                messagebox.showinfo("Success", "Registered successfully!")
        except Exception as e:
            messagebox.showerror("Database Error", str(e))
        finally:
            conn.close()

    def goto_login(self):
        self.mainWindow.destroy()
        # Here you can open the login window or print a message
        print("Go to login window")

# Run it directly
if __name__ == "__main__":
    root = tk.Tk()
    app = signUpWindow(root)
    root.mainloop()
