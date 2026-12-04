import tkinter as tk
from tkinter import messagebox, ttk

CATEGORIES = ["Academic", "Non-academic"]
# placeholder genres until get_genres() is ready
GENRES = ["Fiction", "Computer Science", "Mystery", "Biography"]


class EditBookWindow:
    """Window for editing the library details of one book."""

    def __init__(self, parent, book, on_save):  # build the edit window
        self.book = book
        self.on_save = on_save

        self.window = tk.Toplevel(parent)
        self.window.title("Edit Book")
        self.window.transient(parent)
        self.window.grab_set()

        self.build_info_section()
        self.build_library_section()
        self.build_buttons()
        self.window.bind("<Return>", self.save)

    def build_info_section(self):  # locked fields from Open Library
        frame = ttk.LabelFrame(self.window, text="From Open Library",
                               padding=10)
        frame.pack(fill="x", padx=10, pady=(10, 5))

        authors = ", ".join(a["name"] for a in self.book["authors"])
        fields = [
            ("Title:", self.book["title"]),
            ("Author(s):", authors),
            ("Year:", self.book["year"]),
            ("ISBN:", self.book["isbn"]),
        ]
        # keep the variables on self, or Python deletes their values
        self.info_vars = []
        for row, (label, value) in enumerate(fields):
            var = tk.StringVar(value=str(value))
            self.info_vars.append(var)
            ttk.Label(frame, text=label).grid(
                row=row, column=0, sticky="w", padx=5, pady=2)
            ttk.Entry(frame, textvariable=var, state="readonly",
                      width=40).grid(
                row=row, column=1, sticky="ew", padx=5, pady=2)

        frame.columnconfigure(1, weight=1)

    def build_library_section(self):  # fields the librarian can change
        frame = ttk.LabelFrame(self.window, text="Library details",
                               padding=10)
        frame.pack(fill="x", padx=10, pady=5)

        self.category_var = tk.StringVar(value=self.book["category"])
        self.genre_var = tk.StringVar(value=self.book["genre"])
        self.copies_var = tk.StringVar(value=str(self.book["copies"]))
        self.available_var = tk.StringVar(value=str(self.book["available"]))
        self.shelf_var = tk.StringVar(
            value=self.book.get("shelf_location", ""))

        ttk.Label(frame, text="Category:").grid(
            row=0, column=0, sticky="w", padx=5, pady=2)
        ttk.Combobox(frame, textvariable=self.category_var,
                     values=CATEGORIES, state="readonly").grid(
            row=0, column=1, sticky="ew", padx=5, pady=2)

        ttk.Label(frame, text="Genre:").grid(
            row=1, column=0, sticky="w", padx=5, pady=2)
        ttk.Combobox(frame, textvariable=self.genre_var,
                     values=GENRES, state="readonly").grid(
            row=1, column=1, sticky="ew", padx=5, pady=2)

        entries = [
            ("Copies:", self.copies_var),
            ("Available:", self.available_var),
            ("Shelf location:", self.shelf_var),
        ]
        for row, (label, var) in enumerate(entries, start=2):
            ttk.Label(frame, text=label).grid(
                row=row, column=0, sticky="w", padx=5, pady=2)
            ttk.Entry(frame, textvariable=var).grid(
                row=row, column=1, sticky="ew", padx=5, pady=2)

        frame.columnconfigure(1, weight=1)

    def build_buttons(self):  # Save and Cancel buttons
        frame = ttk.Frame(self.window)
        frame.pack(fill="x", padx=10, pady=(5, 10))
        ttk.Button(frame, text="Cancel",
                   command=self.window.destroy).pack(side="right")
        ttk.Button(frame, text="Save",
                   command=self.save).pack(side="right", padx=5)

    def validate(self):  # return an error message, or None if valid
        try:
            copies = int(self.copies_var.get())
            available = int(self.available_var.get())
        except ValueError:
            return "Copies and Available must be whole numbers."
        if copies < 0:
            return "Copies can't be negative."
        if available < 0 or available > copies:
            return "Available must be between 0 and the number of copies."
        return None

    def save(self, event=None):  # validate, update the book, refresh
        error = self.validate()
        if error:
            messagebox.showerror("Invalid input", error, parent=self.window)
            return
        # these lines become update_book() later
        self.book["category"] = self.category_var.get()
        self.book["genre"] = self.genre_var.get()
        self.book["copies"] = int(self.copies_var.get())
        self.book["available"] = int(self.available_var.get())
        self.book["shelf_location"] = self.shelf_var.get().strip()
        self.on_save()
        self.window.destroy()
