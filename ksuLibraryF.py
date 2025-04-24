import tkinter as tk
from tkinter import ttk, messagebox
import re
import hashlib
import sqlite3
import random
import datetime

class KSULibraryApp:
    def __init__(self):
        # Main window
        self.root = tk.Tk()
        self.root.title("KSU Library")
        self.root.configure(bg="light blue")

        # Initialize database and seed admin
        self.init_db()

        # Start with sign-up window
        self.show_signup_window()
        self.root.mainloop()

    def init_db(self):
        # Create/connect to database
        conn = sqlite3.connect("ksu_library.db")
        cursor = conn.cursor()
        # Users table with role
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                first_name TEXT, last_name TEXT, student_id TEXT PRIMARY KEY,
                password_hash TEXT, email TEXT, phone TEXT, role TEXT
            )
        ''')
        # Books table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS books (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT, author TEXT, category TEXT,
                available_copies INTEGER, reserved_copies INTEGER DEFAULT 0
            )
        ''')
        # Reservations table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS reservations (
                student_id TEXT, book_id INTEGER, reservation_period TEXT,
                FOREIGN KEY(book_id) REFERENCES books(id),
                FOREIGN KEY(student_id) REFERENCES users(student_id)
            )
        ''')
        # Seed admin user
        admin_id = "000000000"
        admin_pass = hashlib.sha256("admin123".encode()).hexdigest()
        cursor.execute("SELECT * FROM users WHERE student_id=?", (admin_id,))
        if not cursor.fetchone():
            cursor.execute(
                "INSERT INTO users VALUES (?, ?, ?, ?, ?, ?,?)",
                ("Admin", "User", admin_id, admin_pass, "admin@ksu.edu.sa", "0500000000","admin")
            )
        conn.commit()
        conn.close()

    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def show_signup_window(self):
        self.clear_window()
        self.root.title("KSU Library - Sign up")
        labels = [
            "First Name", "Last Name", "Student ID (9 digits)",
            "Password (min 6 chars)", "Email (xxx@student.ksu.edu.sa)",
            "Phone (05XXXXXXXX)"
        ]
        # Entries
        self.fName = tk.Entry(self.root)
        self.lName = tk.Entry(self.root)
        self.studentID = tk.Entry(self.root)
        self.password = tk.Entry(self.root, show='*')
        self.email = tk.Entry(self.root)
        self.phone = tk.Entry(self.root)
        entries = [self.fName, self.lName, self.studentID, self.password, self.email, self.phone]

        for i, text in enumerate(labels):
            tk.Label(self.root, text=text).grid(row=i, column=0, sticky='w', padx=10, pady=5)
            entries[i].grid(row=i, column=1, padx=10, pady=5)

        tk.Button(self.root, text="Sign up", command=self.submit_signup).grid(row=6, column=0, pady=10)
        tk.Button(self.root, text="Login", command=self.show_login_window).grid(row=6, column=1, pady=10)

    def submit_signup(self):
        sid = self.studentID.get()
        pwd = self.password.get()
        email = self.email.get()
        phone = self.phone.get()
        # Validation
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
        # Insert into DB
        try:
            conn = sqlite3.connect("ksu_library.db")
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users WHERE student_id=?", (sid,))
            if cursor.fetchone():
                messagebox.showerror("Error", "Student already registered.")
            else:
                cursor.execute(
                    "INSERT INTO users VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (self.fName.get(), self.lName.get(), sid, hashed_pwd, email, phone, "student")
                )
                conn.commit()
                messagebox.showinfo("Success", "Registered successfully!")
                

        except Exception as e:
            messagebox.showerror("Database Error", str(e))
        finally:
            conn.close()

    def show_login_window(self):
        self.clear_window()
        self.root.title("KSU Library - Login")
        # Entries
        self.ID = tk.Entry(self.root)
        self.pwd = tk.Entry(self.root, show='*')
        labels = ["Enter your ID (9 digits)", "Password (min 6 chars)"]
        entries = [self.ID, self.pwd]
        for i, text in enumerate(labels):
            tk.Label(self.root, text=text).grid(row=i, column=0, sticky='w', padx=10, pady=5)
            entries[i].grid(row=i, column=1, padx=10, pady=5)
        tk.Button(self.root, text="Login", command=self.login).grid(row=2, column=0, pady=10)
        tk.Button(self.root, text="Sign Up", command=self.show_signup_window).grid(row=2, column=1, pady=10)

    def login(self):
        student_id = self.ID.get()
        pwd = self.pwd.get()
        if not (student_id.isdigit() and len(student_id) == 9):
            messagebox.showerror("Error!", "Student ID must be 9 digits.")
            return
        if len(pwd) < 6:
            messagebox.showerror("Invalid Input", "Password must be at least 6 characters.")
            return
        hashed_pwd = hashlib.sha256(pwd.encode()).hexdigest()
        try:
            conn = sqlite3.connect("ksu_library.db")
            cursor = conn.cursor()
            cursor.execute("SELECT password_hash, role FROM users WHERE student_id = ?", (student_id,))
            result = cursor.fetchone()
            if result:
                stored_hash, role = result
                if hashed_pwd == stored_hash:
                    if role == "admin":
                        self.show_admin_window()
                    else:
                        self.current_user = student_id
                        self.show_student_window()
                else:
                    messagebox.showerror("Login Failed", "Incorrect password.")
            else:
                messagebox.showerror("Login Failed", "User ID not found.")
        except Exception as e:
            messagebox.showerror("Database Error", str(e))
        finally:
            conn.close()

    def show_admin_window(self):
        self.clear_window()
        self.root.title("Admin Window")
        # Form
        frame = tk.Frame(self.root, bg="light blue")
        frame.pack(pady=20)
        tk.Label(frame, text="Book Title", bg="light blue").pack(anchor="w")
        self.title_entry = tk.Entry(frame, width=20)
        self.title_entry.pack()
        tk.Label(frame, text="Author", bg="light blue").pack(anchor="w")
        self.author_entry = tk.Entry(frame, width=20)
        self.author_entry.pack()
        tk.Label(frame, text="Copies", bg="light blue").pack(anchor="w")
        self.copies_entry = tk.Entry(frame, width=20)
        self.copies_entry.pack()
        tk.Label(frame, text="Category", bg="light blue").pack(anchor="w")
        self.category_var = tk.StringVar(value="Select")
        tk.OptionMenu(frame, self.category_var, "Science", "History", "Math", "Fiction", "Other").pack()
        # Buttons
        btn_frame = tk.Frame(self.root, bg="light blue")
        btn_frame.pack(pady=20)
        tk.Button(btn_frame, text="Add Book", command=self.add_book).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Backup", command=self.backup_data).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Logout", command=self.show_signup_window).pack(side="left", padx=5)
        self.message_label = tk.Label(self.root, text="", bg="light blue")
        self.message_label.pack(pady=5)

    def add_book(self):
        title = self.title_entry.get()
        author = self.author_entry.get()
        category = self.category_var.get()
        copies = self.copies_entry.get()
        if title == "" or author == "" or category == "Select" or copies == "":
            self.message_label.config(text="Please fill all fields", fg="red")
            return
        if not copies.isdigit():
            self.message_label.config(text="Copies must be a number", fg="red")
            return
        # Insert into DB
        conn = sqlite3.connect("ksu_library.db")
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO books (title, author, category, available_copies) VALUES (?, ?, ?, ?)",
            (title, author, category, int(copies))
        )
        conn.commit()
        conn.close()
        reservation = random.randint(10000, 99999)
        self.message_label.config(text=f"Book added! Reservation #: {reservation}", fg="green")
        self.title_entry.delete(0, tk.END)
        self.author_entry.delete(0, tk.END)
        self.copies_entry.delete(0, tk.END)
        self.category_var.set("Select")

    def backup_data(self):
        # Export books table to CSV
        try:
            conn = sqlite3.connect("ksu_library.db")
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM books")
            rows = cursor.fetchall()
            conn.close()
            with open("backup.csv", "w") as f:
                f.write("id,title,author,category,available_copies,reserved_copies\n")
                for r in rows:
                    f.write(",".join(map(str, r)) + "\n")
            self.message_label.config(text="Backup saved!", fg="blue")
        except:
            self.message_label.config(text="Backup failed", fg="red")

    def show_student_window(self):
        self.clear_window()
        self.root.title("Student Window")
        # Notebook tabs
        notebook = ttk.Notebook(self.root)
        tab1 = ttk.Frame(notebook)
        tab2 = ttk.Frame(notebook)
        notebook.add(tab1, text='Reserve a book')
        notebook.add(tab2, text='View reserved books')
        notebook.pack(expand=1, fill='both')
        # Reserve tab
        self.book_listbox = tk.Listbox(tab1, width=50, height=10)
        self.book_listbox.pack(pady=10)
        tk.Label(tab1, text="Enter reservation period:").pack()
        self.period_entry = tk.Entry(tab1)
        self.period_entry.pack(pady=5)
        tk.Button(tab1, text="Reserve Book", command=self.reserve_book).pack(pady=5)
        tk.Button(tab1, text="Logout", command=self.show_signup_window).pack(pady=5)
        # View tab
        frame = tk.Frame(tab2, bg="lightblue")
        frame.pack(padx=10, pady=10, fill='both', expand=True)
        self.tree = ttk.Treeview(frame, columns=('Title', 'Author', 'Category', 'Period'), show='headings')
        for col, txt, width in [('Title','Book Title',160),('Author','Written by',160),('Category','Category',140),('Period','Reservation Period',120)]:
            self.tree.heading(col, text=txt)
            self.tree.column(col, anchor='center', width=width)
        self.tree.pack(pady=10, fill='both', expand=True)
        tk.Button(tab2, text="Logout", command=self.show_signup_window).pack(pady=5)
        # Load data
        self.refresh_books()
        self.refresh_reserved()

    def reserve_book(self):
        sel = self.book_listbox.curselection()
        if not sel:
            messagebox.showerror("Error", "Select a book first.")
            return
        period = self.period_entry.get()
        if not period:
            messagebox.showerror("Error", "Enter reservation period.")
            return
        idx = sel[0]
        book = self.available_books[idx]
        book_id, title, author, _, available, reserved = book
        # Check existing reservation
        conn = sqlite3.connect("ksu_library.db")
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM reservations WHERE student_id=? AND book_id=?", (self.current_user, book_id))
        if cursor.fetchone():
            messagebox.showerror("Error", "You have already reserved this book.")
            conn.close()
            return
        if reserved >= available:
            messagebox.showerror("Error", "No available copies.")
            self.log_transaction(self.current_user, title, author, period, "FAILED")
            conn.close()
            return
        # Reserve
        cursor.execute("INSERT INTO reservations VALUES (?, ?, ?)", (self.current_user, book_id, period))
        cursor.execute("UPDATE books SET reserved_copies = reserved_copies + 1 WHERE id = ?", (book_id,))
        conn.commit()
        conn.close()
        self.log_transaction(self.current_user, title, author, period, "SUCCESS")
        messagebox.showinfo("Done", "Book reserved successfully.")
        self.refresh_books()
        self.refresh_reserved()

    def refresh_books(self):
        conn = sqlite3.connect("ksu_library.db")
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM books")
        self.available_books = cursor.fetchall()
        conn.close()
        self.book_listbox.delete(0, tk.END)
        for book in self.available_books:
            display = f"{book[1]} by {book[2]} - {book[4]-book[5]} available"
            self.book_listbox.insert(tk.END, display)

    def refresh_reserved(self):
        # Clear tree
        for i in self.tree.get_children():
            self.tree.delete(i)
        # Load reserved for current user
        conn = sqlite3.connect("ksu_library.db")
        cursor = conn.cursor()
        cursor.execute(
            "SELECT b.title, b.author, b.category, r.reservation_period "
            "FROM reservations r JOIN books b ON r.book_id=b.id "
            "WHERE r.student_id=?", (self.current_user,)
        )
        rows = cursor.fetchall()
        conn.close()
        for row in rows:
            self.tree.insert('', tk.END, values=row)

    def log_transaction(self, student_id, title, author, period, status):
        with open("transactions.log", "a") as f:
            ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            f.write(f"{ts} | ID: {student_id} | Book: {title} | Author: {author} | Period: {period} | {status}\n")

if __name__ == "__main__":
    KSULibraryApp()
