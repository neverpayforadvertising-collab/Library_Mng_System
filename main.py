import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import os
import sys
import shutil
from datetime import datetime

# --- Helper functions ---
def resource_path(relative_path):
    """ Get absolute path for PyInstaller or normal script """
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

# --- Database setup ---
# home_dir = os.path.expanduser("~")
# db_path = os.path.join(home_dir, "library.db")  # writable location

db_path = r"D:\Projects\sample_db\library.db"

bundled_db = resource_path("library.db")
if not os.path.exists(db_path) and os.path.exists(bundled_db):
    shutil.copyfile(bundled_db, db_path)

# --- Application ---
class LibraryApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Library Management System")
        self.root.geometry("800x500")

        # Window icon
        window_icon_path = resource_path(os.path.join("icon", "window_icon.ico"))
        if os.path.exists(window_icon_path):
            self.root.iconbitmap(window_icon_path)

        # Connect to database
        self.conn = sqlite3.connect(db_path)
        self.cursor = self.conn.cursor()
        self.create_tables()

        # Tabs
        self.tab_control = ttk.Notebook(root)
        self.tab_books = ttk.Frame(self.tab_control)
        self.tab_borrowers = ttk.Frame(self.tab_control)
        self.tab_control.add(self.tab_books, text='Books')
        self.tab_control.add(self.tab_borrowers, text='Borrowers')
        self.tab_control.pack(expand=1, fill="both")

        self.setup_books_tab()
        self.setup_borrowers_tab()

        # Load data
        self.load_books()
        self.load_borrowers()

    # --- Tables ---
    def create_tables(self):
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS books (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                author TEXT NOT NULL,
                year INTEGER
            )
        """)
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS borrowers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                book_id INTEGER,
                borrow_date TEXT,
                return_date TEXT,
                FOREIGN KEY(book_id) REFERENCES books(id)
            )
        """)
        self.conn.commit()

    # --- Books Tab ---
    def setup_books_tab(self):
        frame = self.tab_books
        ttk.Label(frame, text="Title").grid(row=0, column=0, padx=5, pady=5)
        self.entry_title = ttk.Entry(frame)
        self.entry_title.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(frame, text="Author").grid(row=1, column=0, padx=5, pady=5)
        self.entry_author = ttk.Entry(frame)
        self.entry_author.grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(frame, text="Year").grid(row=2, column=0, padx=5, pady=5)
        self.entry_year = ttk.Entry(frame)
        self.entry_year.grid(row=2, column=1, padx=5, pady=5)

        ttk.Button(frame, text="Add Book", command=self.add_book).grid(row=3, column=0, columnspan=2, pady=5)
        ttk.Button(frame, text="Delete Book", command=self.delete_book).grid(row=4, column=0, columnspan=2, pady=5)

        self.tree_books = ttk.Treeview(frame, columns=("ID", "Title", "Author", "Year"), show='headings')
        for col in ("ID", "Title", "Author", "Year"):
            self.tree_books.heading(col, text=col, anchor="center")
            self.tree_books.column(col, anchor="center")
        self.tree_books.grid(row=5, column=0, columnspan=2, sticky="nsew")
        frame.grid_rowconfigure(5, weight=1)
        frame.grid_columnconfigure(1, weight=1)

    # --- Borrowers Tab ---
    def setup_borrowers_tab(self):
        frame = self.tab_borrowers
        ttk.Label(frame, text="Name").grid(row=0, column=0, padx=5, pady=5)
        self.entry_name = ttk.Entry(frame)
        self.entry_name.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(frame, text="Book ID").grid(row=1, column=0, padx=5, pady=5)
        self.entry_book_id = ttk.Entry(frame)
        self.entry_book_id.grid(row=1, column=1, padx=5, pady=5)

        ttk.Button(frame, text="Borrow Book", command=self.borrow_book).grid(row=2, column=0, columnspan=2, pady=5)
        ttk.Button(frame, text="Return Book", command=self.return_book).grid(row=3, column=0, columnspan=2, pady=5)

        self.tree_borrowers = ttk.Treeview(frame, columns=("ID", "Name", "Book ID", "Borrow Date", "Return Date"), show='headings')
        for col in ("ID", "Name", "Book ID", "Borrow Date", "Return Date"):
            self.tree_borrowers.heading(col, text=col, anchor="center")
            self.tree_borrowers.column(col, anchor="center")
        self.tree_borrowers.grid(row=4, column=0, columnspan=2, sticky="nsew")
        frame.grid_rowconfigure(4, weight=1)
        frame.grid_columnconfigure(1, weight=1)

    # --- Book Methods ---
    def add_book(self):
        title = self.entry_title.get()
        author = self.entry_author.get()
        year = self.entry_year.get()
        if not title or not author:
            messagebox.showwarning("Input Error", "Title and Author are required")
            return
        try:
            year_val = int(year) if year else None
        except ValueError:
            messagebox.showwarning("Input Error", "Year must be a number")
            return
        self.cursor.execute("INSERT INTO books (title, author, year) VALUES (?, ?, ?)", (title, author, year_val))
        self.conn.commit()
        self.load_books()
        self.entry_title.delete(0, tk.END)
        self.entry_author.delete(0, tk.END)
        self.entry_year.delete(0, tk.END)

    def delete_book(self):
        selected = self.tree_books.selection()
        if not selected:
            messagebox.showwarning("Selection Error", "Select a book to delete")
            return
        book_id = self.tree_books.item(selected[0])['values'][0]
        self.cursor.execute("DELETE FROM books WHERE id=?", (book_id,))
        self.conn.commit()
        self.load_books()

    def load_books(self):
        for row in self.tree_books.get_children():
            self.tree_books.delete(row)
        for row in self.cursor.execute("SELECT * FROM books"):
            self.tree_books.insert("", tk.END, values=row)

    # --- Borrower Methods ---
    def borrow_book(self):
        name = self.entry_name.get()
        book_id = self.entry_book_id.get()
        if not name or not book_id:
            messagebox.showwarning("Input Error", "Name and Book ID are required")
            return
        try:
            book_id_val = int(book_id)
        except ValueError:
            messagebox.showwarning("Input Error", "Book ID must be a number")
            return
        borrow_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.cursor.execute("INSERT INTO borrowers (name, book_id, borrow_date) VALUES (?, ?, ?)", (name, book_id_val, borrow_date))
        self.conn.commit()
        self.load_borrowers()
        self.entry_name.delete(0, tk.END)
        self.entry_book_id.delete(0, tk.END)

    def return_book(self):
        selected = self.tree_borrowers.selection()
        if not selected:
            messagebox.showwarning("Selection Error", "Select a borrower to mark return")
            return
        borrower_id = self.tree_borrowers.item(selected[0])['values'][0]
        return_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.cursor.execute("UPDATE borrowers SET return_date=? WHERE id=?", (return_date, borrower_id))
        self.conn.commit()
        self.load_borrowers()

    def load_borrowers(self):
        for row in self.tree_borrowers.get_children():
            self.tree_borrowers.delete(row)
        for row in self.cursor.execute("SELECT * FROM borrowers"):
            self.tree_borrowers.insert("", tk.END, values=row)

# --- Run App ---
if __name__ == "__main__":
    root = tk.Tk()
    app = LibraryApp(root)
    root.mainloop()