import tkinter as tk
from Project2 import header
root = tk.Tk()
root.title("Jadwal Kegiatan")

label = tk.Label(root, text=header())
label.pack()

root.mainloop()