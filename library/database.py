import sqlite3
import os

from .validators import validate_book, validate_book_update


class DatabaseModel:
  # Connects directly to the library database when the class is created
  def __init__(self):

    #Locates the main project folder
    project_folder=os.path.dirname(
      os.path.dirname(os.path.abspath(__file__))
    )

    # Locates the data folder
    data_folder=os.path.join(project_folder, "data")

    # Creates the data folder in case it doesn't exist at all
    os.makedirs(data_folder, exist_ok=True)

    # Establishes the database file location
    self.path=os.path.join(data_folder, "library.db")

    self.conn=None

    self.open()
    self.create_tables()

  # Opens the connection to the database
  def open(self):
    if self.conn is None:

      self.conn=sqlite3.connect(self.path)

      # Accesses information from the database using column names
      self.conn.row_factory=sqlite3.Row

      # Enables foerign key support
      self.conn.execute("PRAGMA foreign_keys=ON")

  # Closes the connection to the databse
  def close(self):

    if self.conn is not None:
      self.conn.close()
      self.conn=None

  # Creating the database tables
  def create_tables(self):

    self.conn.executescript("""

      CREATE TABLE IF NOT EXISTS categories (
          category_id INTEGER PRIMARY KEY AUTOINCREMENT,
          category_name TEXT NOT NULL UNIQUE COLLATE NOCASE
      );

      CREATE TABLE IF NOT EXISTS genres (
          genre_id INTEGER PRIMARY KEY AUTOINCREMENT,
          genre_name TEXT NOT NULL COLLATE NOCASE,
          category_id INTEGER NOT NULL,

          UNIQUE(genre_name, category_id),

          FOREIGN KEY(category_id)
            REFERENCES categories(category_id)
      );
      
      CREATE TABLE IF NOT EXISTS authors (
          author_id INTEGER PRIMARY KEY AUTOINCREMENT,
          ol_key TEXT UNIQUE,
          author_name TEXT NOT NULL COLLATE NOCASE
      );
    
      CREATE TABLE IF NOT EXISTS subjects (
          subject_id INTEGER PRIMARY KEY AUTOINCREMENT,
          subject_name TEXT NOT NULL UNIQUE COLLATE NOCASE
      );

      CREATE TABLE IF NOT EXISTS books (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          ol_work_key TEXT UNIQUE,
          isbn TEXT UNIQUE, 
          title TEXT NOT NULL,
          year INTEGER,
          cover_id INTEGER,
          copies INTEGER NOT NULL CHECK(copies>0),
          available INTEGER NOT NULL,

          category_id INTEGER NOT NULL,
          genre_id INTEGER NOT NULL,

          CHECK(available>=0),
          CHECK(available<=copies),

          FOREIGN KEY(category_id)
              REFERENCES categories(category_id),

          FOREIGN KEY(genre_id)
              REFERENCES genres(genre_id)
      );

      CREATE TABLE IF NOT EXISTS book_authors (
          book_id INTEGER NOT NULL,
          author_id INTEGER NOT NULL,

          PRIMARY KEY(book_id, author_id),

          FOREIGN KEY(book_id)
              REFERENCES books(id) ON DELETE CASCADE,

          FOREIGN KEY(author_id)
              REFERENCES authors(author_id)
      );

        CREATE TABLE IF NOT EXISTS book_subjects (
          book_id INTEGER NOT NULL, 
          subject_id INTEGER NOT NULL,

          PRIMARY KEY(book_id, subject_id),

          FOREIGN KEY(book_id)
              REFERENCES books(id) ON DELETE CASCADE, 
          
          FOREIGN KEY(subject_id)
              REFERENCES subjects(subject_id)
      );

      """)

      self.conn.commit()

# Finds a category or adds it if it doesn't exist
def _get_category_id(self, category):

    result=self.conn.execute("""
        SELECT category_id FROM categories
        WHERE category_name=?
    """, (category,)).fetchone()

    if result is not None:
        return result["category_id"]

    cursor=self.conn.execute("""
        INSERT INTO categories(category_name)
        VALUES(?)
    """, (category,))

    return cursor.lastrowid

# Finds a genre or adds it if it doesn't exist
def _get_genre_id(self, genre, category_id):

     result=self.conn.execute("""
          SELECT genre_id FROM genres
          WHERE genre_name=? AND category_id=?
      """, (genre, category_id)).fetchone()

      if result is not None:
          return result["genre_id"]

      cursor=self.conn.execute("""
          INSERT INTO genres(genre_name, category_id)
          VALUES(?, ?)
          """,
          (genre, category_id)
          )
  
      return cursor.lastrowid

# Finds an author or adds the author if it is necessary
    def _get_author_id(self, author):

        name=author["name"]
        ol_key=author["ol_key"]

        # Looks for the author using their Open Library key
        if ol_key:
            result=self.conn.execute("""
                SELECT author_id FROM authors
                WHERE ol_key=?
            """, (ol_key,)).fetchone()

        else:
            # If there isn't an Open Library key, default to using the name
            result=self.conn.execute("""
                SELECT author_id FROM authors
                WHERE author_name=?
            """, (name,)).fetchone()
          
        if result is not None:
            return result["author_id"]

        # Adding a new author
        cursor=self.conn.execute("""
            INSERT INTO authors(ol_key, author_name)
            VALUES(?, ?)
        """, (ol_key, name))

        return cursor.lastrowid
      
    # Finds a book subject or instead adds it if it's necessary
    def _get_subject_id(self, subject):

        result=self.conn.execute("""
            SELECT subject_id FROM subjects
            WHERE subject_name=?
        """, (subject,)).fetchone()

        if result is not None:
            return result["subject_id"]

        cursor=self.conn.execute("""
            INSERT INTO subjects(subject_name)
            VALUES(?)
        """, (subject,))

        return cursor.lastrowid

      # Adds a new book
      def add_book(self, book):

          # Checks the information of the book
          book=validate_book(book)

          try:

              # Finds or adds the category
              category_id=self._get_category_id(book["category"])

              # Locates or adds the genre
              genre_id=self._get_genre_id(
                book["genre"], category_id
              )

              # Adds the main book record
              cursor=self.conn.cursor()

              cursor.execute("""
                  INSERT INTO books (
                      ol_work_key,
                      isbn,
                      title,
                      year,
                      cover_id,
                      copies,
                      available,
                      category_id,
                      genre_id
                  )

                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)

            """, (
                book["ol_work_key"],
                book["isbn"],
                book["title"],
                book["year"],
                book["cover_id"],
                book["copies"],
                book["available"],
                category_id,
                genre_id
            ))

            # Gets the ID of the new book added
            book_id=cursor.lastrowid

            # Correlates the book to its author
            for author in book["authors"]:

                author_id=self._get_author_id(author)

                self.conn.execute("""
                    INSERT INTO book_authors(book_id, author_id)
                    VALUES(?, ?)
                """, (book_id, author_id))

                # Connects the book to its subjects
                for subject in book["subjects"]:

                    subject_id = self._get_subject_id(subject)

                    self.conn.execute("""
                        INSERT INTO book_subjects(book_id, subject_id)
                        VALUES(?, ?)
                    """, (book_id, subject_id))
                # Saving all the changes
                self.conn.commit()

                return book_id

            except sqlite3.IntegrityError as error
                self.conn.roolback()

                raise ValueError(
                  "The ISBN or Open Library work key already exists, "
                  "or the book information conflicts with the database."
                ) from error

          except Exception:
              self.conn.rollback()
              raise

  # Eseentially retrieves one book using its ID
    def get_book(self, book_id):

        cursor=self.conn.cursor()

        cursor.execute("""
            SELECT
                books.id,
                books.ol_work_key,
                books.isbn,
                books.title,
                books.year,
                books.cover_id,
                books.copies,
                books.available,
                categories.category_name AS category,
                genres.genre_name AS genre

            FROM books

            JOIN categories
                ON books.category_id=categories.category_id

            JOIN genres
                ON books.genre_id=genres.genre_id

            WHERE books.id=?

        """, (book_id,))
        result=cursor.fetchone()

        if result is None:
            return None

        book=dict(result)

        # Getting the authors connected to the book
        cursor.execute("""
            SELECT authors.ol_key, authors.author_name AS name

            FROM authors

            JOIN book_authors
                ON authors.author_id = book_authors.author_id

            WHERE book authors.book_id=?

            ORDER BY authors.author_name

        """, (book_id,))
        authors=cursor.fetchall()

        book["authors"]=[]

        for author in authors:
            book["authors"].append(dict(author))

        # Fetches the subjects of the book from the database 
        cursor.execute("""
            SELECT subjects.subject_name

            FROM subjects

            JOIN book_subjects
                ON subjects.subject_id=book_subjects.subject_id

            WHERE book subjects.book_id=?

            ORDER BY subjects.subject_name

        """, (book_id,))
        subjects=cursor.fetchall()
        book["subjects"]=[]

        for subject in subjects:
          book["subjects"].append(subject["subject_name"])

        return book

    # Retrieves all of the books
    def get_all_books(self):
        cursor=self.conn.cursor()

        cursor.execute("""
            SELECT id FROM books
            ORDER BY title
        """)
        results=cursor.fetchall()
        books=[]

        for result in results:
            book=self.get_book(result["id"])
            books.append(book)
        return books

    # Searching for the books
    def search_books(self, text, field, category=None, genre=None):
        # Only allows these particular search ares
        search_fields={
            "id": "books.id",
            "ol_work_key": "books.ol_work_key",
            "isbn": "books.isbn",
            "title": "books.title",
            "year": "books.year",
            "author": "authors.author_name",
            "subject": "subjects.subject_name",
        }
        if field not in search_fields:
            raise ValueError("Invalid search area.")

        query="""
            SELECT DISTINCT books.id

            FROM books
            JOIN categories
                ON books.category_id=categories.category_id

            JOIN genres
                ON books.genre_id=genres.genre_id

            LEFT JOIN book_authors
                ON books.id=book_authors.book_id

            LEFT JOIN authors
                ON book_authors.author_id=authors.author_id

            LEFT JOIN book_subjects
                ON books.id=book_subjects.book_id

            LEFT JOIN subjects
                ON book_subjects.subject_id=subjects.subject_id

            WHERE 1=1
        """
        values=[]

        # Searches by the selected area
        if text:
            if field=="id" or field=="year":
                try:
                  text=int(text)
                except (ValueError, TypeError):
                    return []

                query+=" AND " + search_fields[field]+" = ?"
                values.append(text)
            else:
                query+=" AND "+search_fields[field]+" LIKE ?"
                values.append("%" + text.strip() + "%")

        # Filtering by category
        if category:
            query+=" AND categories.category_name = ?"
            values.append(category)

        # Filtering by genre
        if genre:
            query+=" AND genres.genre_name = ?"
            values.append(genre)

        query+=" ORDER BY books.title"
        cursor=self.conn.cursor()
        cursor.execute(query, values)
        results=cursor.fetchall()

        books=[]
        for result in results:
            book=self.get_book(result["id"])
            books.append(book)
        return books

    # Updating a present/existing book
    def update_book(
        self, book_id, copies, available,
        category, genre,
    ):

      # Checking the book information before updating
      copies, available, category, genre=(
          validate_book_update(
              copies, available, category, genre)
      )
      try:
        # Finding or adding the category and genre
            category_id=self._get_category_id(category)
            genre_id=self._get_genre_id(genre, category_id)
            cursor=self.conn.cursor()

            cursor.execute("""
                UPDATE books
                SET
                    copies=?,
                    available=?,
                    category_id=?,
                    genre_id=?

                WHERE id=?
          """, (
              copies,
              available,
              category_id,
              genre_id,
              book_id
          ))
          self.conn.commit()
          return cursor.rowcount>0

      except Exception:
          self.conn.rollback()
          raise

  # Deleting a book
    def delete_book(self, book_id):
        cursor=self.conn.cursor()
        cursor.execute("""
            DELETE FROM books
            WHERE id=?
        """, (book_id,))
        self.conn.commit()
        return cursor.rowcount>0

  # Included to retrieve all of the categories
    def get_categories(self):
        cursor=self.conn.cursor()
        cursor.execute("""
            SELECT category_name
            FROM categories
            ORDER BY category_name
        """)
        results=cursor.fetchall()
        categories=[]

        for result in results:
            categories.append(result["category_name"])
        return categories

    # Retrieving and returning a sorted list that contains genre names, and may be filtered based on category
    def get_genres(self, category=None):
        cursor=self.conn.cursor()
        if category:
            cursor.execute("""
                SELECT genres.genre_name

                FROM genres

                JOIN categories
                    ON genres.category_id=categories.category_id

                WHERE categories.category_name=?

                ORDER BY genres.genre_name

            """, (category,))
        else:

            cursor.execute("""
                SELECT DISTINCT genre_name
                FROM genres
                ORDER BY genre_name
            """)
        results=cursor.fetchall()

        genres=[]

        for result in results:
            genres.append(result["genre_name"])
        return genres

    # Counting the books based on genre
    def count_by_genre(self):
        cursor=self.conn.cursor()
        cursor.execute("""
            SELECT
                genres.genre_name,
                COUNT(books.id) AS total

            FROM genres

            LEFT JOIN books
                ON genres.genre_id=books.genre_id

            GROUP BY genres.genre_id

            ORDER BY genres.genre_name
        """)
        results=cursor.fetchall()
        counts={}
        for result in results:
            counts[result["genre_name"]]=result["total"]
        return counts

    # Counting the books based on category
    def count_by_category(self):
    cursor=self.conn.cursor()
    cursor.execute("""
        SELECT
            categories.category_name,
            COUNT(books.id) AS total
        FROM categories

        LEFT JOIN books
            ON categories.category_id=books.category_id

        GROUP BY categories.category_id

        ORDER BY categories.category_name
    """)      
    results=cursor.fetchall()
    counts={}
    for result in results:
        counts[result["category_name"]]=result["total"]
    return counts


