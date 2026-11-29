import tkinter as tk
from tkinter import ttk


class Dashboard:
    """Main catalogue window of the Library Inventory Screener."""

    def __init__(self, root): # build the main window
        self.root = root
        self.root.title("Library Inventory Screener")
        self.root.geometry("1000x600")
        self.root.minsize(800, 500)

        # holds the search bar, table and buttons added later
        self.main_frame = ttk.Frame(self.root, padding=10)
        self.main_frame.pack(fill="both", expand=True)
