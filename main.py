import tkinter as tk
from ui.dashboard import VisionApp

def main():
    root = tk.Tk()
    app = VisionApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()

