import tkinter as tk 
from tkinter import ttk
from tkinter import messagebox 
from openlibrary import search_books, get_book_details, get_cover_url 

class AddBookWindow(tk.Toplevel):
  def __init__(self, parent):
    super().__init__(parent)
    self.title("Add Book")
    self.results = []
    self.selected_book = {}
    self.search_field = tk.StringVar()
    self.search_field.set("title")

    self.search_text = tk.StringVar()
    self.book_title = tk.StringVar()
    self.book_authors = tk.StringVar()
    self.book_year = tk.StringVar()
    self.book_cover = tk.StringVar()

    self.create_widgets()

  def create_widgets(self):
    search_frame = tk.Frame(self)
    search_frame.pack(padx=10, pady=10)

    tk.Radiobutton(search_frame, text="Title", variable=self.search_field, value="title").grid(row=0, column=0)

    tk.Radiobutton(search_frame, text="Author", variable=self.search_field, value="author").grid(row=0, column=1)
    tk.Entry(search_frame, textvariable=self.search_text, width=30).grid(row=1, column=0, columnspan=2)
    tk.Button(search_frame, text="Search", command=self.search).grid(row=1, column=2, padx=5)

    results_frame = tk.Frame(self)
    results_frame.pack(fill="both", expand=True, padx=10, pady=10)
    self.table = ttk.Treeview(results_frame, columns=("author", "year"), selectmode="browse", height=6)
    self.table.heading("#0", text="Title")
    self.table.heading("author", text="Author")
    self.table.heading("year", text="Year")
    self.table.column("#0", width=270)
    self.table.column("author", width=180)
    self.table.column("year", width=70)

    scrollbar = ttk.Scrollbar(results_frame, orient=tk.VERTICAL, command=self.table.yview)
    self.table.config(yscrollcommand=scrollbar.set)

    scrollbar.pack(side="right", fill="y")
    self.table.pack(side="left", fill="both", expand=True)
    self.table.bind("<<TreeviewSelect>>", self.select_book)

    details_frame = tk.Frame(self)
    details_frame.pack(padx=10, pady=10)

    fields = [ ("Title", self.book_title), ("Author", self.book_authors), ("First publication year", self.book_year),("Cover URL", self.book_cover)]
    for row, field in enumerate(fields):
      tk.Label(details_frame, text=field[0]).grid(row=row, column=0, sticky="w", padx=5)
      tk.Label(details_frame, textvariable=field[1]).grid(row=row, column=1, sticky="w")
    tk.Button(self, text="Close", command=self.destroy).pack(pady=10)
  def clear_details(self):
    self.selected_book = {}
    self.book_title.set("")
    self.book_authors.set("")
    self.book_year.set("")
    self.book_cover.set("")

  def search(self):
    query = self.search_text.get()
    self.clear_details()
    self.results = []
    for row in self.table.get_children():
      self.table.delete(row)
    if not query:
      messagebox.showwarning("Search", "Enter a title or author.")
      return
    try:
      books = search_books(self.search_field.get(), query)
    except OSError:
      messagebox.showerror("Search Failed", "Could not Reach Open Library")
      return
    self.results = [get_book_details(book) for book in books]
    if not self.results:
      messagebox.showinfo("Search results", "No matching books found.")
      return 
    for row, book in enumerate(self.results):
      author = ", ".join(book["authors"])
      year = book["year"]
      if year is None:
        year = ""
      self.table.insert("", "end", iid=str(row), text=book["title"], values=(author, year))
  def select_book(self, event):
    selected = event.widget.selection()
    if not selected:
      self.clear_details()
      return

    book = self.results[int(selected[0])]
    self.selected_book = book 
    self.book_title.set(book["title"])
    self.book_authors.set(", ".join(book["authors"]))
    if book["year"] is None:
      self.book_year.set("")
    else:
      self.book_year.set(str(book["year"]))
    self.book_cover.set(get_cover_url(book["cover_id"]))
