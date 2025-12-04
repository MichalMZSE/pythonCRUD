import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3


def init_db():
    conn = sqlite3.connect("filmy.db")
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS filmy (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tytul TEXT NOT NULL,
            rezyser TEXT,
            rok INTEGER,
            ocena REAL
        )
    """)
    conn.commit()
    conn.close()


def load_data():
    for row in tree.get_children():
        tree.delete(row)

    conn = sqlite3.connect("filmy.db")
    c = conn.cursor()
    c.execute("SELECT * FROM filmy")
    rows = c.fetchall()
    conn.close()

    for r in rows:
        tree.insert("", tk.END, values=r)


def add_film():
    t = entry_tytul.get()
    r = entry_rezyser.get()
    rok = entry_rok.get()
    oc = entry_ocena.get()

    if t == "":
        messagebox.showwarning("Błąd", "Tytuł nie może być pusty!")
        return

    conn = sqlite3.connect("filmy.db")
    c = conn.cursor()
    c.execute("INSERT INTO filmy (tytul, rezyser, rok, ocena) VALUES (?, ?, ?, ?)",
              (t, r, rok, oc))
    conn.commit()
    conn.close()

    load_data()
    clear_form()


def delete_film():
    selected = tree.focus()
    if not selected:
        messagebox.showwarning("Błąd", "Nie wybrano filmu!")
        return

    values = tree.item(selected)["values"]
    film_id = values[0]

    conn = sqlite3.connect("filmy.db")
    c = conn.cursor()
    c.execute("DELETE FROM filmy WHERE id = ?", (film_id,))
    conn.commit()

    c.execute("SELECT COUNT(*) FROM filmy")
    count = c.fetchone()[0]

    if count == 0:
        c.execute("DELETE FROM sqlite_sequence WHERE name='filmy'")
        conn.commit()

    conn.close()
    load_data()



def search_films():
    term = entry_search.get()

    for row in tree.get_children():
        tree.delete(row)

    conn = sqlite3.connect("filmy.db")
    c = conn.cursor()
    c.execute("SELECT * FROM filmy WHERE tytul LIKE ?", (f"%{term}%",))
    rows = c.fetchall()
    conn.close()

    for r in rows:
        tree.insert("", tk.END, values=r)


def clear_form():
    entry_tytul.delete(0, tk.END)
    entry_rezyser.delete(0, tk.END)
    entry_rok.delete(0, tk.END)
    entry_ocena.delete(0, tk.END)


def open_edit_window(event):
    selected = tree.focus()
    if not selected:
        return

    values = tree.item(selected)["values"]
    film_id = values[0]

    edit_win = tk.Toplevel(root)
    edit_win.title("Edytuj Film")
    edit_win.geometry("300x250")

    tk.Label(edit_win, text="Tytuł").pack()
    e_tytul = tk.Entry(edit_win)
    e_tytul.pack()
    e_tytul.insert(0, values[1])

    tk.Label(edit_win, text="Reżyser").pack()
    e_rezyser = tk.Entry(edit_win)
    e_rezyser.pack()
    e_rezyser.insert(0, values[2])

    tk.Label(edit_win, text="Rok").pack()
    e_rok = tk.Entry(edit_win)
    e_rok.pack()
    e_rok.insert(0, values[3])

    tk.Label(edit_win, text="Ocena").pack()
    e_ocena = tk.Entry(edit_win)
    e_ocena.pack()
    e_ocena.insert(0, values[4])

    def update_film():
        conn = sqlite3.connect("filmy.db")
        c = conn.cursor()
        c.execute("""
            UPDATE filmy 
            SET tytul=?, rezyser=?, rok=?, ocena=? 
            WHERE id=?
        """, (e_tytul.get(), e_rezyser.get(), e_rok.get(), e_ocena.get(), film_id))
        conn.commit()
        conn.close()

        load_data()
        edit_win.destroy()

    tk.Button(edit_win, text="Zapisz zmiany", command=update_film).pack(pady=10)


root = tk.Tk()
root.title("Katalog Filmów – CRUD")
root.geometry("800x500")


frame_form = tk.Frame(root, padx=10, pady=10)
frame_form.pack(side=tk.LEFT, fill=tk.Y)

tk.Label(frame_form, text="Tytuł").pack()
entry_tytul = tk.Entry(frame_form)
entry_tytul.pack()

tk.Label(frame_form, text="Reżyser").pack()
entry_rezyser = tk.Entry(frame_form)
entry_rezyser.pack()

tk.Label(frame_form, text="Rok").pack()
entry_rok = tk.Entry(frame_form)
entry_rok.pack()

tk.Label(frame_form, text="Ocena").pack()
entry_ocena = tk.Entry(frame_form)
entry_ocena.pack()

tk.Button(frame_form, text="Dodaj Film", command=add_film).pack(pady=10)
tk.Button(frame_form, text="Usuń Wybrany", command=delete_film).pack(pady=10)

tk.Label(frame_form, text="Szukaj po tytule").pack(pady=(30,5))
entry_search = tk.Entry(frame_form)
entry_search.pack()
tk.Button(frame_form, text="Szukaj", command=search_films).pack(pady=5)
tk.Button(frame_form, text="Pokaż wszystko", command=load_data).pack(pady=10)


frame_table = tk.Frame(root)
frame_table.pack(side=tk.RIGHT, expand=True, fill=tk.BOTH)

columns = ("id", "tytul", "rezyser", "rok", "ocena")
tree = ttk.Treeview(frame_table, columns=columns, show="headings")

for col in columns:
    tree.heading(col, text=col.capitalize())
    tree.column(col, width=100)

tree.pack(expand=True, fill=tk.BOTH)

tree.bind("<Double-1>", open_edit_window)

init_db()
load_data()
root.mainloop()
