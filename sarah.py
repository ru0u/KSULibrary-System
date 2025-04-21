import tkinter as tk
from tkinter import ttk


class ReservedBookViewer:
    def __init__(self, root):
        self.root = root
        self.root.title("View Reserved Books")
        self.root.geometry("700x400")
        self.root.configure(bg="lightblue")

        tab_nav = ttk.Notebook(self.root)
        self.tab_view = ttk.Frame(tab_nav)
        tab_nav.add(self.tab_view, text='View Reserved Books')
        tab_nav.pack(expand=1, fill='both')

        self.setup_view_tab()

    def setup_view_tab(self):
        frame = tk.Frame(self.tab_view, bg="lightblue")
        frame.pack(padx=10, pady=10, fill='both', expand=True)

        # Treeview
        self.tree = ttk.Treeview(frame, columns=('Title', 'Author', 'Category', 'Period'), show='headings')
        self.tree.heading('Title', text='Book Title')
        self.tree.heading('Author', text='Written by')
        self.tree.heading('Category', text='Category')
        self.tree.heading('Period', text='Reservation Period')

        self.tree.column('Title', anchor='center', width=160)
        self.tree.column('Author', anchor='center', width=160)
        self.tree.column('Category', anchor='center', width=140)
        self.tree.column('Period', anchor='center', width=120)

        self.tree.pack(pady=10, fill='both', expand=True)

        self.load_dummy_data()

        # Logout button
        logout_bttn = tk.Button(self.tab_view, text="Logout", bg="SystemButtonFace", fg="black", width=10, command=self.logout)
        logout_bttn.pack(pady=5)

    def load_dummy_data(self):
        dummy_reservs = [
            {"title": "Learning Python", "author": "Mark Lutz", "category": "Programming", "period": "6 days"},
            {"title": "Atomic Habits", "author": "James Clear", "category": "Self-help", "period": "10 days"},
            {"title": "AI Basics", "author": "Andrew Ng", "category": "AI", "period": "9 days"}
        ]

        for book in dummy_reservs:
            self.tree.insert('', tk.END, values=(book["title"], book["author"], book["category"], book["period"]))

    def logout(self):
        self.root.destroy()
        signup_window()  



def signup_window():
    signup_root = tk.Tk()
    signup_root.title("Sign-Up")
    signup_root.geometry("300x200")
    signup_root.configure(bg="white")

    label = tk.Label(signup_root, text="Welcome to the Sign-Up Window!", font=("Arial", 12))
    label.pack(pady=60)

    signup_root.mainloop()


# Launch student window
if __name__ == "__main__":
    root = tk.Tk()
    viewer = ReservedBookViewer(root)
    root.mainloop()