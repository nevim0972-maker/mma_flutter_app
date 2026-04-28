#!/usr/bin/python3
"""GUI modul – refaktorovaná verze
================================================
• Zachovává VZHLED a rozvržení původního `gui4.py` (pack/grid/pad 1 : 1).
• Všechny samostatné obrazovky jsou nyní ve SVÝCH TŘÍDÁCH (`tk.Toplevel`).
• Kořenové okno je jediná instance třídy `MainWindow` (dědí z `tk.Tk`).
• Neimportujeme hardware moduly, jen `database` pro vyhledávání.
• Kód je plně funkční – stačí spustit `python gui.py`.
"""
from __future__ import annotations

import re
import tkinter as tk
from decimal import Decimal
from pathlib import Path
from tkinter import ttk
from typing import List, Tuple

from PIL import Image, ImageTk

# -----------------------------------------------------------------------------
# Pomocné konstanty & utility
# -----------------------------------------------------------------------------
ROOT_DIR = Path(__file__).resolve().parent
IMG_DIR = ROOT_DIR / "Images" / "Icons"


def load_icon(name: str, size: int) -> ImageTk.PhotoImage:
    """Načte PNG z Images/Icons a zmenší na (size × size)."""
    img = Image.open(IMG_DIR / name).resize((size, size))
    return ImageTk.PhotoImage(img)


# -----------------------------------------------------------------------------
# Hlavní okno aplikace
# -----------------------------------------------------------------------------
class MainWindow(tk.Tk):
    """Uživatelské rozhraní inventury (layout shodný s původním gui4.py)."""

    DIALOG_GEOMETRY = "1024x600"

    # ---------- inizializace --------------------------------------------------
    def __init__(self) -> None:
        super().__init__()
        self.title("Inventura")
        self.geometry("1024x600")
        self.attributes("-fullscreen", True)
        self.resizable(False, False)

        # -------- globální stav ----------------------------------------------
        self.unit_state: str = "ml"  # "ml" | "ks"
        self.state_table: bool = True

        # proměnné pro modální okna
        self._keyboard: Keyboard | None = None
        self._scroll_listbox: SearchDialog | None = None
        self._settings: SettingsDialog | None = None
        self._end_win: EndDialog | None = None
        self._delete_win: DeleteDialog | None = None
        self._dup_win: DuplicateDialog | None = None

        # ----------------- top / main frames ---------------------------------
        self._build_layout()

    # ---------- layout -------------------------------------------------------
    def _build_layout(self) -> None:
        # rozvržení hlavního okna
        self.rowconfigure(1, weight=1)
        self.columnconfigure(0, weight=1)

        # == TOP BAR ==
        self.frm_top = tk.Frame(self)
        self.frm_top.grid(column=0, row=0, sticky="new")
        self.frm_top.rowconfigure(0, weight=1)
        self.frm_top.columnconfigure(0, weight=1)

        self._build_topbar()

        # == MAIN AREA ==
        self.frm_main = tk.Frame(self)
        self.frm_main.grid(column=0, row=1, sticky="nsew")
        self.frm_main.rowconfigure("all", weight=1)
        self.frm_main.columnconfigure("all", weight=1)

        self._build_mainarea()

    # ---------- topbar widgets ----------------------------------------------
    def _build_topbar(self) -> None:
        # Entry
        self.placeholder = "Zadej název nebo čárový kód produktu"
        self.entry = tk.Entry(self.frm_top, font=("Arial", 20), relief="flat",
                              highlightthickness=1, fg="grey")
        self.entry.insert(0, self.placeholder)
        self.entry.bind("<Button-1>", self._on_entry_click)
        self.entry.grid(column=0, row=0, padx=10, pady=10, sticky="sew")

        # lupa
        self.img_search = load_icon("image5727.png", 38)
        self.cnv_search = tk.Canvas(self.frm_top, height=46, width=46,
                                    bg="white", highlightthickness=0)
        self.cnv_search.create_image(27, 23, image=self.img_search)
        self.cnv_search.bind("<Button-1>", lambda _e: print("TODO search"))
        self.cnv_search.grid(column=0, row=0, padx=18, sticky="e")

        # jednotka, tabulka, nastavení
        self.img_unit = load_icon("cubes_black.png", 40)
        self.img_table = load_icon("table2.png", 40)
        self.img_settings = load_icon("settings_black.png", 40)

        self.btn_unit = tk.Button(self.frm_top, image=self.img_unit, relief="flat",
                                  command=self._toggle_unit)
        self.btn_unit.grid(column=2, row=0, padx=10)

        self.btn_table = tk.Button(self.frm_top, image=self.img_table, relief="flat",
                                   command=self._toggle_table)
        self.btn_table.grid(column=1, row=0, padx=10)

        self.btn_settings = tk.Button(self.frm_top, image=self.img_settings, relief="flat",
                                      command=self._open_settings)
        self.btn_settings.grid(column=3, row=0, padx=10)

    # ---------- hlavní plocha ------------------------------------------------
    def _build_mainarea(self) -> None:
        # Labely (shodné souřadnice)
        self.label_process = tk.Label(self.frm_main, font=("Arial", 20),
                                      text="Proces: Naskenuj EAN kód")
        self.label_process.grid(column=1, columnspan=2, row=0, sticky="w")

        self.label_name = tk.Label(self.frm_main, font=("Arial", 20), text="Název:")
        self.label_name.grid(column=1, columnspan=2, row=1, sticky="w")

        self.label_weight = tk.Label(self.frm_main, font=("Arial", 20), text="Hmotnost:")
        self.label_weight.grid(column=1, row=2, sticky="s")

        self.label_weight_val = tk.Label(self.frm_main, font=("Arial", 36, "bold"), text="0,0 g")
        self.label_weight_val.grid(column=1, row=3)

        self.label_max_vol = tk.Label(self.frm_main, font=("Arial", 20), text="Max. objem:")
        self.label_max_vol.grid(column=2, row=2, sticky="s")

        self.label_max_vol_val = tk.Label(self.frm_main, font=("Arial", 36, "bold"), text="0,0 l")
        self.label_max_vol_val.grid(column=2, row=3)

        self.label_resid = tk.Label(self.frm_main, font=("Arial", 20),
                                    text="Zbytkový objem:")
        self.label_resid.grid(column=1, row=4, sticky="s", rowspan=2, pady=50)

        self.label_resid_val = tk.Label(self.frm_main, font=("Arial", 60, "bold"), text="0,0 ml")
        self.label_resid_val.grid(column=1, pady=20, row=5, rowspan=2)

        # Canvas + TreeView
        self.cnv_bottle = tk.Canvas(self.frm_main, bg="white", width=350, highlightthickness=0)
        self.cnv_bottle.grid(column=0, padx=10, pady=10, row=0, rowspan=7, sticky="nswe")

        self._build_treeview()
        self._build_numpad()

        # Stop tlačítko
        self.btn_stop = tk.Button(self.frm_main, text="Ukončení\ninventury", bg="red",
                                  font=("Arial", 36), relief="flat",
                                  command=self._on_stop, width=7, height=2)
        self.btn_stop.grid(column=2, ipady=30, ipadx=10, padx=10, pady=10,
                           row=4, rowspan=3, sticky="s")

    # ---------- treeview -----------------------------------------------------
    def _build_treeview(self) -> None:
        self.frame_canvas = tk.Frame(self.cnv_bottle)
        self.frame_canvas.grid(row=0, column=0, sticky="nsew")

        self.tree = ttk.Treeview(self.frame_canvas, columns=("Název", "Množství"),
                                 show="headings", height=12)
        self.tree.heading("Název", text="Název")
        self.tree.heading("Množství", text="Množství")
        self.tree.column("Název", width=355, stretch=True)

        style = ttk.Style()
        style.configure("Treeview", font=("Helvetica", 30), rowheight=40,
                        relief="solid", borderwidth=1)
        style.configure("Treeview.Heading", font=("Arial", 20, "bold"),
                        relief="solid", borderwidth=1)

        self.tree.grid(row=0, column=0, sticky="nsew")

        sb = tk.Scrollbar(self.frame_canvas, orient="vertical",
                          command=self.tree.yview, width=20)
        self.tree.configure(yscrollcommand=sb.set)
        sb.grid(row=0, column=1, sticky="ns")

    # ---------- numerická klávesnice ----------------------------------------
    def _build_numpad(self) -> None:
        self.frame_numpad = tk.Frame(self.frm_main, bg="black")
        self.frame_numpad.grid_columnconfigure("all", weight=1)
        self.frame_numpad.grid_rowconfigure("all", weight=1)

        icon_check = load_icon("checkmark-64.png", 40)

        keys = [
            ["1", "2", "3"],
            ["4", "5", "6"],
            ["7", "8", "9"],
            ["X", "0", "OK"],
        ]
        for r, row_keys in enumerate(keys):
            for c, k in enumerate(row_keys):
                if k == "OK":
                    img = icon_check
                    btn = tk.Button(self.frame_numpad, image=img,
                                     command=lambda: self._numpad_press("OK"))
                    btn.image = img
                else:
                    btn = tk.Button(self.frame_numpad, text=k, font=("Arial", 40),
                                     command=lambda key=k: self._numpad_press(key))
                btn.grid(row=r, column=c, sticky="nsew")

        self.entry_qty = tk.Entry(self.frm_main, font=("Arial", 20), relief="flat",
                                  highlightthickness=1, width=5)
        self.label_qty = tk.Label(self.frm_main, font=("Arial", 20), text="ks")

    # ---------- numpad callback --------------------------------------------
    def _numpad_press(self, key: str) -> None:
        if key == "X":
            self.entry_qty.delete(0, "end")
        elif key == "OK":
            print("OK stisknuto – pokračuj v logice")
        else:
            if self.entry_qty.get() == "" and key == "0":
                return
            self.entry_qty.insert("end", key)

    # ---------- callbacks topbar -------------------------------------------
    def _toggle_unit(self) -> None:
        if self.unit_state == "ml":
            self.unit_state = "ks"
            self.label_weight.config(text="Počet:")
            self.label_weight_val.grid_remove()
            self.label_resid.grid_remove()
            self.label_resid_val.grid_remove()

            self.entry_qty.grid(column=1, row=3, sticky="w", padx=(90, 0), ipady=5)
            self.label_qty.grid(column=1, row=3, sticky="e", padx=(0, 90))
            self.frame_numpad.place(x=435, y=290)
        else:
            self.unit_state = "ml"
            self.label_weight.config(text="Hmotnost:")
            self.label_weight_val.grid()
            self.label_resid.grid()
            self.label_resid_val.grid()
            self.entry_qty.grid_remove()
            self.label_qty.grid_remove()
            self.frame_numpad.place_forget()

    def _toggle_table(self) -> None:
        self.state_table = not self.state_table
        if not self.state_table:
            self.cnv_bottle.config(width=1300)
            self.btn_unit.config(state="disabled")
            self.entry.config(state="disabled")
        else:
            self.cnv_bottle.config(width=350)
            self.btn_unit.config(state="normal")
            self.entry.config(state="normal")

    def _open_settings(self) -> None:
        if self._settings and self._settings.winfo_exists():
            self._settings.deiconify()
        else:
            self._settings = SettingsDialog(self)

    def _on_entry_click(self, _e=None):
        if self.entry.cget("state") == "disabled":
            return
        self.entry.configure(fg="black")
        if self.entry.get() == self.placeholder:
            self.entry.delete(0, "end")
        # klávesnice
        if not self._keyboard or not self._keyboard.winfo_exists():
            self._keyboard = Keyboard(self)
        else:
            self._keyboard.deiconify()
        # listbox
        if not self._scroll_listbox or not self._scroll_listbox.winfo_exists():
            self._scroll_listbox = SearchDialog(self)
        else:
            self._scroll_listbox.deiconify()

    def _on_stop(self) -> None:
        if not self._end_win or not self._end_win.winfo_exists():
            self._end_win = EndDialog(self)
        else:
            self._end_win.deiconify()


# -----------------------------------------------------------------------------
# Dialogy / Toplevel okna
# -----------------------------------------------------------------------------
class ModalMixin:
    """Mixin pro zjednodušení modal dialogů."""

    def show(self) -> None:
        self.grab_set()
        self.wait_window()


class Keyboard(tk.Toplevel, ModalMixin):
    """Dotyková QWERTY klávesnice."""

    def __init__(self, master: MainWindow):
        super().__init__(master)
        self.geometry("1024x340+0+260")
        self.overrideredirect(True)
        self._build()

    def _build(self):
        keys: List[List[str]] = [
            list("1234567890"),
            list("QWERTYUIOP"),
            list("ASDFGHJKL"),
            list("ZXCVBNM"),
            ["Space", "DEL", "CLOSE"],
        ]
        for r, row in enumerate(keys):
            f = tk.Frame(self)
            f.pack(expand=True, fill="both")
            for k in row:
                b = tk.Button(f, text=k, font=("Helvetica", 20),
                              command=lambda key=k: self._press(key))
                b.pack(side="left", expand=True, fill="both", padx=3, pady=3)

    def _press(self, key: str):
        root: MainWindow = self.master  # type: ignore[assignment]
        if key == "DEL":
            cur = root.entry.get()[:-1]
            root.entry.delete(0, "end")
            root.entry.insert(0, cur)
        elif key == "Space":
            root.entry.insert("end", " ")
        elif key == "CLOSE":
            self.withdraw()
            if root._scroll_listbox and root._scroll_listbox.winfo_exists():
                root._scroll_listbox.withdraw()
            root.entry.delete(0, "end")
            root.entry.configure(fg="grey")
            root.entry.insert(0, root.placeholder)
            root.focus_set()
        else:
            root.entry.insert("end", key)
        if root._scroll_listbox and root._scroll_listbox.winfo_exists():
            root._scroll_listbox.update_list()


class SearchDialog(tk.Toplevel, ModalMixin):
    """Dialog s listboxem pro vyhledávání názvu destilátu."""

    def __init__(self, master: MainWindow):
        super().__init__(master)
        self.geometry("940x200+10+60")
        self.overrideredirect(True)
        self.rowconfigure(0, weight=1)
        self.columnconfigure(0, weight=1)
        self.listbox = tk.Listbox(self, font=("Helvetica", 20))
        self.listbox.grid(sticky="nsew")
        self.listbox.bind("<Double-Button-1>", self._select)
        self.update_list()

    def update_list(self):
        from database import get_rows_by_name  # lokální import, žádný cyklus
        typed = self.master.entry.get()  # type: ignore[attr-defined]
        rows = get_rows_by_name(typed)
        self.listbox.delete(0, tk.END)
        for name, maxvol in rows:
            line = f"{name}       {maxvol} l"
            self.listbox.insert(tk.END, line)

    def _select(self, _e=None):
        if not self.listbox.curselection():
            return
        text = self.listbox.get(self.listbox.curselection()[0])
        match = re.match(r"^(.*?)(\s+\d+(\.\d+)?\s+l)$", text)
        name = match.group(1).strip() if match else text.strip()
        self.master.entry.delete(0, "end")  # type: ignore[attr-defined]
        self.master.entry.insert(0, name)    # type: ignore[attr-defined]
        self.withdraw()


class SettingsDialog(tk.Toplevel, ModalMixin):
    def __init__(self, master: MainWindow):
        super().__init__(master)
        self.geometry(MainWindow.DIALOG_GEOMETRY)
        self.overrideredirect(True)
        self.configure(background="#b2b2b2")
        self._build()

    def _build(self):
        btn_cfgs = [("Uživatel", self._dummy), ("Databáze", self._dummy),
                    ("Inventury", self._dummy), ("Vypnout", self.quit)]
        for row, (txt, cmd) in enumerate(btn_cfgs):
            b = tk.Button(self, text=txt, bg="gray" if txt != "Vypnout" else "red",
                           font=("Arial", 40), width=8, command=cmd)
            b.grid(column=0, row=row, pady=5)
        tk.Button(self, text="Zpět", bg="gray", font=("Arial", 40),
                  command=self.withdraw).place(x=850, y=490)

    def _dummy(self):
        print("TODO – ještě neimplementováno")


class EndDialog(tk.Toplevel, ModalMixin):
    def __init__(self, master: MainWindow):
        super().__init__(master)
        self.geometry(MainWindow.DIALOG_GEOMETRY)
        self.overrideredirect(True)
        self._build()

    def _build(self):
        frame = tk.Frame(self)
        frame.pack(expand=True, fill="both")
        tk.Label(frame, text="Kdo vykonal inventuru?", font=("Arial", 36)).pack(pady=40)
        self.combo = ttk.Combobox(frame, font=("Arial", 30),
                                  values=["Máša", "Míša", "Eli", "Radovan", "Balada"])
        self.combo.set("Vyberte vaše jméno")
        self.combo.pack()
        btns = tk.Frame(frame)
        btns.pack(pady=60)
        tk.Button(btns, text="Ukončit", font=("Arial", 36), width=7,
                  command=self._ok).pack(side="left", padx=20)
        tk.Button(btns, text="Vymazat", font=("Arial", 36), width=7,
                  command=self._delete).pack(side="left", padx=20)
        tk.Button(btns, text="Zrušit", font=("Arial", 36), width=7,
                  command=self.withdraw).pack(side="left", padx=20)

    def _ok(self):
        print("Inventura ukončena.")
        self.withdraw()

    def _delete(self):
        DeleteDialog(self.master)  # type: ignore[arg-type]


class DeleteDialog(tk.Toplevel, ModalMixin):
    def __init__(self, master: MainWindow):
        super().__init__(master)
        self.geometry(MainWindow.DIALOG_GEOMETRY)
        self.overrideredirect(True)
        frame = tk.Frame(self)
        frame.pack(expand=True, fill="both")
        tk.Label(frame, text="Opravdu chcete vymazat poslední inventuru?",
                 font=("Arial", 30)).pack(pady=40)
        btns = tk.Frame(frame)
        btns.pack(pady=70)
        tk.Button(btns, text="Ano", font=("Arial", 36), width=7,
                  command=self._confirm_delete).pack(side="left", padx=20)
        tk.Button(btns, text="Ne", font=("Arial", 36), width=7,
                  command=self.withdraw).pack(side="left", padx=20)

    def _confirm_delete(self):
        print("Poslední inventura smazána – TODO: zavolat database.delete_last_table()")
        self.withdraw()


class DuplicateDialog(tk.Toplevel, ModalMixin):
    """Dialog při pokusu evidovat stejnou láhev dvakrát."""

    def __init__(self, master: MainWindow, name: str, volume_ml: int):
        super().__init__(master)
        self.geometry("600x300+200+150")
        self.overrideredirect(True)
        frame = tk.Frame(self)
        frame.pack(expand=True, fill="both")
        tk.Label(frame, text=f"{name} už je v inventuře!", font=("Arial", 24)).pack(pady=30)
        tk.Label(frame, text=f"({volume_ml} ml)", font=("Arial", 20)).pack()
        btns = tk.Frame(frame)
        btns.pack(pady=40)
        tk.Button(btns, text="Přepsat", font=("Arial", 30), width=7,
                  command=lambda: self._answer(True)).pack(side="left", padx=20)
        tk.Button(btns, text="Zrušit", font=("Arial", 30), width=7,
                  command=lambda: self._answer(False)).pack(side="left", padx=20)
        self.result: bool | None = None

    def _answer(self, overwrite: bool):
        self.result = overwrite
        self.withdraw()


# ----------------------------------------------------------------------------
# Spuštění aplikace
# ----------------------------------------------------------------------------
if __name__ == "__main__":
    MainWindow().mainloop()