import csv
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from library.gui.edit_book import CATEGORIES, GENRES, EditBookWindow

# (column id, heading text, width) for the catalogue table
COLUMNS = (
    ("title", "Title", 250),
    ("authors", "Author(s)", 120),
    ("year", "Year", 70),
    ("isbn", "ISBN", 120),
    ("category", "Category", 120),
    ("genre", "Genre", 120),
    ("copies", "Copies", 70),
    ("available", "Available", 70),
)
COLUMN_IDS = [col_id for col_id, _, _ in COLUMNS]

# temporary sample data until the database is ready
SAMPLE_BOOKS = [
    {"id": 1, "title": "After the Funeral", "year": 1953,
     "authors": [{"ol_key": "OL0001A", "name": "Agatha Christie"}],
     "isbn": "9780000000011", "category": "Non-academic",
     "genre": "Mystery", "copies": 3, "available": 2},
    {"id": 2, "title": "Third Girl", "year": 1966,
     "authors": [{"ol_key": "OL0001A", "name": "Agatha Christie"}],
     "isbn": "9780000000028", "category": "Non-academic",
     "genre": "Mystery", "copies": 2, "available": 2},
    {"id": 3, "title": "Introduction to Algorithms", "year": 2009,
     "authors": [{"ol_key": "OL0002A", "name": "Thomas H. Cormen"},
                 {"ol_key": "OL0003A", "name": "Charles E. Leiserson"}],
     "isbn": "9780000000035", "category": "Academic",
     "genre": "Computer Science", "copies": 4, "available": 1},
]


def count_text(count):  # "1 book" or "3 books"
    return f"{count} book{'' if count == 1 else 's'}"


class Dashboard:
    """Main catalogue window of the Library Inventory Screener."""

    def __init__(self, root):  # build the main window
        self.root = root
        self.root.title("Library Inventory Screener")
        self.root.geometry("1000x600")
        self.root.minsize(960, 500)
        self.root.protocol("WM_DELETE_WINDOW", self.quit_app)

        # holds every section of the window
        self.main_frame = ttk.Frame(self.root, padding=10)
        self.main_frame.pack(fill="both", expand=True)

        # stands in for the database until it's connected;
        # copy each book too, so edits never change SAMPLE_BOOKS
        self.books = [dict(book) for book in SAMPLE_BOOKS]
        self.sort_column = None  # column currently sorted by
        self.sort_reverse = False  # True when sorted descending
        # shared by the Books menu and the button row
        self.actions = [
            ("Add Book", self.add_book),
            ("Edit", self.edit_book),
            ("Delete", self.delete_book),
            ("View Details", self.view_details),
        ]

        self.build_menu_bar()
        self.build_search_bar()
        self.build_status_bar()  # before the buttons so it sits below them
        self.build_buttons()  # before the table so buttons stay visible
        self.build_table()
        self.reload_books()

    def build_menu_bar(self):  # Books, View and File menus
        menu_frame = ttk.Frame(self.main_frame)
        menu_frame.pack(fill="x", pady=(0, 5))

        self.add_menu(menu_frame, "Books", self.actions)
        self.add_menu(menu_frame, "View", [
            ("Refresh", self.reload_books),
            ("Statistics", self.show_stats),
        ])
        self.add_menu(menu_frame, "File", [
            ("Export to CSV", self.export_csv),
            (None, None),  # separator
            ("Quit", self.quit_app),
        ])

    def add_menu(self, parent, label, items):  # one Menubutton + Menu
        button = ttk.Menubutton(parent, text=label)
        menu = tk.Menu(button, tearoff=0)
        button["menu"] = menu
        for item_label, command in items:
            if item_label is None:
                menu.add_separator()
            else:
                menu.add_command(label=item_label, command=command)
        button.pack(side="left")

    def build_search_bar(self):  # search box, filters and buttons
        self.search_text = tk.StringVar()
        self.search_field = tk.StringVar(value="Title")
        self.category_filter = tk.StringVar(value="All")
        self.genre_filter = tk.StringVar(value="All")

        search_frame = ttk.Frame(self.main_frame)
        search_frame.pack(fill="x", pady=(0, 10))

        # buttons first, on the right, so they never get squeezed out
        ttk.Button(search_frame, text="Clear",
                   command=self.clear_search).pack(side="right", padx=5)
        ttk.Button(search_frame, text="Search",
                   command=self.search).pack(side="right", padx=5)

        ttk.Label(search_frame, text="Search:").pack(side="left", padx=5)
        search_entry = ttk.Entry(search_frame, textvariable=self.search_text,
                                 width=10)
        search_entry.pack(side="left", padx=5, fill="x", expand=True)
        search_entry.bind("<Return>", self.search)
        ttk.Combobox(search_frame, textvariable=self.search_field,
                     values=["Title", "Author", "ISBN"], state="readonly",
                     width=8).pack(side="left", padx=5)

        filters = [
            ("Category:", self.category_filter, CATEGORIES),
            ("Genre:", self.genre_filter, GENRES),
        ]
        for label, var, values in filters:
            ttk.Label(search_frame, text=label).pack(side="left", padx=5)
            ttk.Combobox(search_frame, textvariable=var,
                         values=["All"] + values, state="readonly",
                         width=16).pack(side="left", padx=5)

    def build_table(self):  # catalogue table with scrollbar
        table_frame = ttk.Frame(self.main_frame)
        table_frame.pack(fill="both", expand=True)

        self.tree = ttk.Treeview(
            table_frame, columns=COLUMN_IDS,
            show="headings", selectmode="browse")

        for col_id, heading, width in COLUMNS:
            self.tree.heading(col_id, text=heading,
                              command=lambda c=col_id: self.sort_by(c))
            self.tree.column(col_id, width=width,
                             anchor="center" if width == 70 else "w")

        scrollbar = ttk.Scrollbar(
            table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        # pack the scrollbar first so it never gets squeezed out
        scrollbar.pack(side="right", fill="y")
        self.tree.pack(side="left", fill="both", expand=True)

    def build_status_bar(self):  # book count at the bottom of the window
        self.status_text = tk.StringVar()
        ttk.Label(self.main_frame, textvariable=self.status_text,
                  anchor="w").pack(side="bottom", fill="x", pady=(5, 0))

    def build_buttons(self):  # action buttons below the table
        button_frame = ttk.Frame(self.main_frame)
        button_frame.pack(side="bottom", fill="x", pady=(10, 0))

        for text, command in self.actions:
            ttk.Button(button_frame, text=text,
                       command=command).pack(side="left", padx=5)

    def reload_books(self):  # will use get_all_books() later
        self.refresh_table(self.books)

    def refresh_table(self, books):  # reload rows from a book list
        self.tree.delete(*self.tree.get_children())
        for book in books:
            self.tree.insert("", "end", iid=str(book["id"]),
                             values=self.book_values(book))
        self.status_text.set(count_text(len(books)))

    def book_values(self, book):  # row values in column order
        authors = ", ".join(a["name"] for a in book["authors"])
        return (book["title"], authors, book["year"], book["isbn"],
                book["category"], book["genre"], book["copies"],
                book["available"])

    def sort_by(self, col_id):  # sort by a column, toggling direction
        reverse = col_id == self.sort_column and not self.sort_reverse
        self.sort_column = col_id
        self.sort_reverse = reverse
        index = COLUMN_IDS.index(col_id)
        self.books = sorted(self.books,
                            key=lambda b: self.book_values(b)[index],
                            reverse=reverse)
        self.reload_books()

    def clear_search(self):  # reset all search inputs
        self.search_text.set("")
        self.search_field.set("Title")
        self.category_filter.set("All")
        self.genre_filter.set("All")

    def search(self, event=None):  # print inputs for now
        print("Search:", self.search_text.get())
        print("Field:", self.search_field.get())
        print("Category:", self.category_filter.get())
        print("Genre:", self.genre_filter.get())

    def get_selected_id(self):  # selected book id, or None
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("No selection",
                                   "Please select a book first.")
            return None
        return int(selected[0])

    def find_book(self, book_id):  # the book with this id
        for book in self.books:
            if book["id"] == book_id:
                return book

    def add_book(self):  # placeholder until the Add window is ready
        messagebox.showinfo("Add Book", "The Add Book window is coming.")

    def edit_book(self):  # open the Edit window for the selected book
        book_id = self.get_selected_id()
        if book_id is None:
            return
        book = self.find_book(book_id)
        # keep a reference so the window's variables aren't deleted
        self.edit_window = EditBookWindow(self.root, book,
                                          self.reload_books)

    def delete_book(self):  # confirm, then remove the selected book
        book_id = self.get_selected_id()
        if book_id is None:
            return
        title = self.find_book(book_id)["title"]
        if messagebox.askyesno("Delete", f"Delete '{title}'?"):
            self.books = [b for b in self.books if b["id"] != book_id]
            self.reload_books()

    def view_details(self):  # placeholder: show the selected id
        book_id = self.get_selected_id()
        if book_id is None:
            return
        messagebox.showinfo("View Details", f"View book {book_id}")

    def show_stats(self):  # placeholder until the stats window is ready
        messagebox.showinfo("Statistics",
                            "The statistics window is coming.")

    def export_csv(self):  # save every book to a CSV file
        path = filedialog.asksaveasfilename(
            title="Export to CSV", defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")])
        if not path:
            return
        with open(path, "w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow([heading for _, heading, _ in COLUMNS])
            for book in self.books:
                writer.writerow(self.book_values(book))
        messagebox.showinfo("Export to CSV",
                            f"Exported {count_text(len(self.books))}")

    def quit_app(self):  # ask before closing the app
        if messagebox.askokcancel("Quit",
                                  "Close the Library Inventory Screener?"):
            self.root.destroy()
