import tkinter as tk
from ui import TaskManagerApp


def main():
    root = tk.Tk()
    app = TaskManagerApp(root)
    app.run()


if __name__ == "__main__":
    main()
