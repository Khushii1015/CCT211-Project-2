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

    self,open()
    self.create_tables()

