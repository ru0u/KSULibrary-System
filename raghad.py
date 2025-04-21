import tkinter as tk
import random

#Functions

def add_book():
    title = title_entry.get()
    author = author_entry.get()
    category = category_var.get()
    copies = copies_entry.get()

    if title == "" or author == "" or category == "Select" or copies == "":
        message_label.config(text="Please fill all fields", fg="red")
        return

    if not copies.isdigit():
        message_label.config(text="Copies must be a number", fg="red")
        return

    reservation = random.randint(10000, 99999)


    with open("books.txt", "a") as f:
        f.write(f"{title},{author},{category},{copies},{reserved},{reservation}\n")

    message_label.config(text=f"Book added! Reservation #: {reservation}", fg="green")

    title_entry.delete(0, tk.END)
    author_entry.delete(0, tk.END)
    copies_entry.delete(0, tk.END)
    category_var.set("Select")

def backup_data():
    try:
        with open("books.txt", "r") as f:
            data = f.read()
        with open("backup.csv", "w") as b:
            b.write(data)
        message_label.config(text="Backup saved!", fg="blue")
    except:
        message_label.config(text="Backup failed", fg="red")

def logout():
    message_label.config(text="Logged out", fg="black")
    root.destroy()

#Main Window 

root = tk.Tk()
root.title("Admin Window")
root.geometry("400x430")
root.config(bg="light blue")

#Form Frame 

form_frame = tk.Frame(root, bg="light blue")
form_frame.pack(pady=20)

tk.Label(form_frame, text="Book Title", bg="light blue").pack(anchor="w")
title_entry = tk.Entry(form_frame, width=20)
title_entry.pack()

tk.Label(form_frame, text="Author", bg="light blue").pack(anchor="w")
author_entry = tk.Entry(form_frame, width=20)
author_entry.pack()

tk.Label(form_frame, text="Copies", bg="light blue").pack(anchor="w")
copies_entry = tk.Entry(form_frame, width=20)
copies_entry.pack()

tk.Label(form_frame, text="Category", bg="light blue").pack(anchor="w")
category_var = tk.StringVar()
category_var.set("Select")
category_menu = tk.OptionMenu(form_frame, category_var, "Science", "History", "Math", "Fiction", "Other")
category_menu.config(width=20)
category_menu.pack()

#Button Frame

button_frame = tk.Frame(root, bg="light blue")
button_frame.pack(pady=45)

tk.Button(button_frame, text="Add Book", width=10, command=add_book).pack(side="left", padx=5)
tk.Button(button_frame, text="Backup", width=10, command=backup_data).pack(side="left", padx=5)
tk.Button(button_frame, text="Logout", width=10, command=logout).pack(side="left", padx=5)

#Message Label 

message_label = tk.Label(root, text="", bg="light blue", font=("Arial", 10))
message_label.pack(pady=5)

root.mainloop()