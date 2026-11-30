import tkinter as tk

from library.gui.dashboard import Dashboard


def main():  # start the app
    root = tk.Tk()
    Dashboard(root)
    root.mainloop()


if __name__ == "__main__":
    main()
