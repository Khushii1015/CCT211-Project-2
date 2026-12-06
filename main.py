import tkinter as tk

from dashboard import Dashboard


# Starts the app
def main():
    root = tk.Tk()
    Dashboard(root)
    root.mainloop()


if __name__ == "__main__":
    main()
