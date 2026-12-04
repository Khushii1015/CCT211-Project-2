import csv
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from library.gui.edit_book import CATEGORIES, GENRES, EditBookWindow

# (column id, heading text) for the catalogue table
COLUMNS = (
    ("title", "Title"),
    ("authors", "Author(s)"),
    ("year", "Year"),
    ("isbn", "ISBN"),
    ("category", "Category"),
    ("genre", "Genre"),
    ("copies", "Copies"),
    ("available", "Available"),
)
COLUMN_IDS = [col_id for col_id, _ in COLUMNS]

# temporary sample data until the database is ready
SAMPLE_BOOKS = [
    {
        "id": 1,
        "title": "After the Funeral",
        "authors": [{"ol_key": "OL0001A", "name": "Agatha Christie"}],
        "year": 1953,
        "isbn": "9780000000011",
        "category": "Non-academic",
        "genre": "Mystery",
        "copies": 3,
        "available": 2,
    },
    {
        "id": 2,
        "title": "Third Girl",
        "authors": [{"ol_key": "OL0001A", "name": "Agatha Christie"}],
        "year": 1966,
        "isbn": "9780000000028",
        "category": "Non-academic",
        "genre": "Mystery",
        "copies": 2,
        "available": 2,
    },
    {
        "id": 3,
        "title": "Introduction to Algorithms",
        "authors": [
            {"ol_key": "OL0002A", "name": "Thomas H. Cormen"},
            {"ol_key": "OL0003A", "name": "Charles E. Leiserson"},
        ],
        "year": 2009,
        "isbn": "9780000000035",
        "category": "Academic",
        "genre": "Computer Science",
        "copies": 4,
        "available": 1,
    },
]


class Dashboard:
    """Main catalogue window of the Library Inventory Screener."""

    def __init__(self, root):  # build the main window
        self.root = root
        self.root.title("Library Inventory Screener")
        self.root.geometry("1000x600")
        self.root.minsize(800, 500)
        self.root.protocol("WM_DELETE_WINDOW", self.quit_app)

        # holds the search bar, table and buttons added later
        self.main_frame = ttk.Frame(self.root, padding=10)
        self.main_frame.pack(fill="both", expand=True)

        # stands in for the database until it's connected;
        # copy each book too, so edits never change SAMPLE_BOOKS
        self.books = [dict(book) for book in SAMPLE_BOOKS]
        self.sort_column = None  # column currently sorted by
        self.sort_reverse = False  # True when sorted descending

        self.build_menu_bar()
        self.build_search_bar()
        self.build_status_bar()  # before the buttons so it sits below them
        self.build_buttons()  # before the table so buttons stay visible
        self.build_table()
        self.reload_books()

    def build_menu_bar(self):  # Books, View and File menus
        menu_frame = ttk.Frame(self.main_frame)
        menu_frame.pack(fill="x", pady=(0, 5))

        books_button = ttk.Menubutton(menu_frame, text="Books")
        books_menu = tk.Menu(books_button, tearoff=0)
        books_button["menu"] = books_menu
        books_menu.add_command(label="Add Book", command=self.add_book)
        books_menu.add_command(label="Edit", command=self.edit_book)
        books_menu.add_command(label="Delete", command=self.delete_book)
        books_menu.add_command(label="View Details",
                               command=self.view_details)

        view_button = ttk.Menubutton(menu_frame, text="View")
        view_menu = tk.Menu(view_button, tearoff=0)
        view_button["menu"] = view_menu
        view_menu.add_command(label="Refresh", command=self.reload_books)
        view_menu.add_command(label="Statistics", command=self.show_stats)

        file_button = ttk.Menubutton(menu_frame, text="File")
        file_menu = tk.Menu(file_button, tearoff=0)
        file_button["menu"] = file_menu
        file_menu.add_command(label="Export to CSV",
                              command=self.export_csv)
        file_menu.add_separator()
        file_menu.add_command(label="Quit", command=self.quit_app)

        books_button.pack(side="left")
        view_button.pack(side="left")
        file_button.pack(side="left")

    def build_search_bar(self):  # search box, filters and buttons
        self.search_text = tk.StringVar()
        self.search_field = tk.StringVar(value="Title")
        self.category_filter = tk.StringVar(value="All")
        self.genre_filter = tk.StringVar(value="All")

        self.search_frame = ttk.Frame(self.main_frame)
        self.search_frame.pack(fill="x", pady=(0, 10))

        ttk.Label(self.search_frame, text="Search:").grid(
            row=0, column=0, padx=5)

        search_entry = ttk.Entry(
            self.search_frame, textvariable=self.search_text)
        search_entry.grid(row=0, column=1, padx=5, sticky="ew")
        search_entry.bind("<Return>", self.search)

        ttk.Combobox(
            self.search_frame, textvariable=self.search_field,
            values=["Title", "Author", "ISBN"], state="readonly",
            width=8).grid(row=0, column=2, padx=5)

        ttk.Label(self.search_frame, text="Category:").grid(
            row=0, column=3, padx=5)
        ttk.Combobox(
            self.search_frame, textvariable=self.category_filter,
            values=["All"] + CATEGORIES, state="readonly",
            width=12).grid(row=0, column=4, padx=5)

        ttk.Label(self.search_frame, text="Genre:").grid(
            row=0, column=5, padx=5)
        ttk.Combobox(
            self.search_frame, textvariable=self.genre_filter,
            values=["All"] + GENRES, state="readonly",
            width=16).grid(row=0, column=6, padx=5)

        ttk.Button(self.search_frame, text="Search",
                   command=self.search).grid(row=0, column=7, padx=5)
        ttk.Button(self.search_frame, text="Clear",
                   command=self.clear_search).grid(row=0, column=8, padx=5)

        # only the search box gets extra width
        self.search_frame.columnconfigure(1, weight=1)

    def build_table(self):  # catalogue table with scrollbar
        table_frame = ttk.Frame(self.main_frame)
        table_frame.pack(fill="both", expand=True)

        self.tree = ttk.Treeview(
            table_frame, columns=COLUMN_IDS,
            show="headings", selectmode="browse")

        for col_id, heading in COLUMNS:
            self.tree.heading(col_id, text=heading,
                              command=lambda c=col_id: self.sort_by(c))
            if col_id == "title":
                self.tree.column(col_id, width=250)
            elif col_id in ("year", "copies", "available"):
                self.tree.column(col_id, width=70, anchor="center")
            else:
                self.tree.column(col_id, width=120)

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

        ttk.Button(button_frame, text="Add Book",
                   command=self.add_book).pack(side="left", padx=5)
        ttk.Button(button_frame, text="Edit",
                   command=self.edit_book).pack(side="left", padx=5)
        ttk.Button(button_frame, text="Delete",
                   command=self.delete_book).pack(side="left", padx=5)
        ttk.Button(button_frame, text="View Details",
                   command=self.view_details).pack(side="left", padx=5)

    def reload_books(self):  # will use get_all_books() later
        self.refresh_table(self.books)

    def refresh_table(self, books):  # reload rows from a book list
        self.tree.delete(*self.tree.get_children())
        for book in books:
            self.tree.insert("", "end", iid=str(book["id"]),
                             values=self.book_values(book))
        count = len(books)
        self.status_text.set(f"{count} book{'' if count == 1 else 's'}")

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

    def add_book(self):  # placeholder until the Add window is ready
        messagebox.showinfo("Add Book", "The Add Book window is coming.")

    def edit_book(self):  # open the Edit window for the selected book
        book_id = self.get_selected_id()
        if book_id is None:
            return
        book = next(b for b in self.books if b["id"] == book_id)
        # keep a reference so the window's variables aren't deleted
        self.edit_window = EditBookWindow(self.root, book,
                                          self.reload_books)

    def delete_book(self):  # confirm, then remove the selected book
        book_id = self.get_selected_id()
        if book_id is None:
            return
        title = self.tree.item(str(book_id))["values"][0]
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
        try:
            with open(path, "w", newline="", encoding="utf-8") as file:
                writer = csv.writer(file)
                writer.writerow([heading for _, heading in COLUMNS])
                for book in self.books:
                    writer.writerow(self.book_values(book))
        except OSError as error:
            messagebox.showerror("Export failed", str(error))
            return
        count = len(self.books)
        messagebox.showinfo("Export to CSV", f"Exported {count} "
                            f"book{'' if count == 1 else 's'} to {path}")

    def quit_app(self):  # ask before closing the app
        if messagebox.askokcancel("Quit",
                                  "Close the Library Inventory Screener?"):
            self.root.destroy()
