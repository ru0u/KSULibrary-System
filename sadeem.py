import tkinter as tk  # to build gui
from tkinter import messagebox  # popups
import re  # input format validation
import hashlib  # hash before saving
import sqlite3  # connects to db

class loginWindow:
    def __init__(self, Window):
        self.Window = Window
        self.Window.title("KSU Library - Login")
        self.Window.configure(bg="Light blue")
        self.frame = tk.Frame(Window, bg="dark blue")

        # Entry fields
        self.ID = tk.Entry(Window)
        self.password = tk.Entry(Window, show='*')

        labels = [
            "Enter your ID (9 digits)",
            "Password (min 6 chars)"
        ]
        entries = [self.ID, self.password]

        for i, label in enumerate(labels):
            tk.Label(Window, text=label).grid(row=i, column=0, sticky='w', padx=10, pady=5)
            entries[i].grid(row=i, column=1, padx=10, pady=5)

        tk.Button(Window, text="Login", command=self.login).grid(row=2, column=0, pady=10)

    def login(self):
        student_id = self.ID.get()
        pwd = self.password.get()

        # Input validation
        if not (student_id.isdigit() and len(student_id) == 9):
            messagebox.showerror("Error!", "Student ID must be 9 digits.")
            return
        if len(pwd) < 6:
            messagebox.showerror("Invalid Input", "Password must be at least 6 characters.")
            return

        hashed_pwd = hashlib.sha256(pwd.encode()).hexdigest()

        try:
            conn = sqlite3.connect("ksulibrary.db")
            cursor = conn.cursor()
            cursor.execute("SELECT password_hash, role FROM users WHERE student_id = ?", (student_id,))
            result = cursor.fetchone()

            if result:
                stored_hash, role = result
                if hashed_pwd == stored_hash:
                    if role == "admin":
                        messagebox.showinfo("Login Successful", "Welcome Admin!")
                        # HERE CODE TO OPEN ADMIN WINDOW
                    else:
                        messagebox.showinfo("Login Successful", "Welcome Student!")
                        # HERE CODE TO OPEN STUDENT WINDOW
                else:
                    messagebox.showerror("Login Failed", "Incorrect password.")
            else:
                messagebox.showerror("Login Failed", "User ID not found.")

        except Exception as e:
            messagebox.showerror("Database Error", str(e))
        finally:
            conn.close()


# Run it directly
if __name__ == "__main__":
    root = tk.Tk()
    app = loginWindow(root)
    root.mainloop()
