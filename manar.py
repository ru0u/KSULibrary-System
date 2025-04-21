import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import datetime

# Connect to your database
conn = sqlite3.connect("ksu_library.db")
cursor = conn.cursor()

# Create books and reservations tables if not exist
cursor.execute('''CREATE TABLE IF NOT EXISTS books (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT,
    author TEXT,
    category TEXT,
    available_copies INTEGER,
    reserved_copies INTEGER DEFAULT 0
)''')

cursor.execute('''CREATE TABLE IF NOT EXISTS reservations (
    student_id TEXT,
    book_id INTEGER,
    reservation_period TEXT,
    FOREIGN KEY(book_id) REFERENCES books(id)
)''')

# Sample books (run once to populate for testing)
# cursor.execute("INSERT INTO books (title, author, category, available_copies) VALUES (?, ?, ?, ?)",
#                ("Python Basics", "John Smith", "Programming", 3))
# conn.commit()

def reserve_book():
    selected = book_listbox.curselection()
    if not selected:
        messagebox.showerror("Error", "Select a book first.")
        return

    period = period_entry.get()
    if not period:
        messagebox.showerror("Error", "Enter reservation period.")
        return

    student_id = "123456789"  # You can change this based on logged-in user
    book_index = selected[0]
    book = available_books[book_index]
    book_id = book[0]
    title = book[1]
    author = book[2]
    available = book[4]
    reserved = book[5]

    # Check if already reserved
    cursor.execute("SELECT * FROM reservations WHERE student_id = ? AND book_id = ?", (student_id, book_id))
    if cursor.fetchone():
        messagebox.showerror("Error", "You have already reserved this book.")
        return

    if reserved >= available:
        messagebox.showerror("Error", "No available copies.")
        log_transaction(student_id, title, author, period, "FAILED")
        return

    # Reserve the book
    cursor.execute("INSERT INTO reservations (student_id, book_id, reservation_period) VALUES (?, ?, ?)",
                   (student_id, book_id, period))
    cursor.execute("UPDATE books SET reserved_copies = reserved_copies + 1 WHERE id = ?", (book_id,))
    conn.commit()

    log_transaction(student_id, title, author, period, "SUCCESS")
    messagebox.showinfo("Done", "Book reserved successfully.")
    refresh_books()


def log_transaction(student_id, title, author, period, status):
    with open("transactions.log", "a") as f:
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        f.write(f"{timestamp} | ID: {student_id} | Book: {title} | Author: {author} | Period: {period} | {status}\n")


def refresh_books():
    global available_books
    cursor.execute("SELECT * FROM books")
    available_books = cursor.fetchall()
    book_listbox.delete(0, tk.END)
    for book in available_books:
        display = f"{book[1]} by {book[2]} - {book[4]-book[5]} available"
        book_listbox.insert(tk.END, display)


# GUI
window = tk.Tk()
window.title("Reserve a Book")

book_listbox = tk.Listbox(window, width=50, height=10)
book_listbox.pack(pady=10)

tk.Label(window, text="Enter reservation period:").pack()
period_entry = tk.Entry(window)
period_entry.pack(pady=5)

reserve_btn = tk.Button(window, text="Reserve Book", command=reserve_book)
reserve_btn.pack(pady=10)


refresh_books()
window.mainloop()