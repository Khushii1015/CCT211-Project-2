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
