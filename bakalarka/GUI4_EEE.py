
#!/usr/bin/python3
import tkinter as tk
from PIL import ImageTk, Image
import tkinter.ttk as ttk
import re
from tkinter import font
from database import get_rows_by_name

# -----------------------------------------------
# Hlavní třída GUI
# -----------------------------------------------
class GUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Inventura")
        self.geometry("1024x600")
        self.attributes('-fullscreen', True)
        self.resizable(width=False, height=False)

        # Nastavení layoutu
        self.rowconfigure(1, weight=1)
        self.columnconfigure(0, weight=1)

        # Vytvoření rámců
        self.frame_top = tk.Frame(self)
        self.frame_top.grid(column=0, row=0, sticky="new")
        self.frame_top.rowconfigure(0, weight=1)
        self.frame_top.columnconfigure(0, weight=1)

        self.frame_main = tk.Frame(self)
        self.frame_main.grid(column=0, row=1, sticky="nsew")
        self.frame_main.rowconfigure("all", weight=1)
        self.frame_main.columnconfigure("all", weight=1)

        # Stavové proměnné
        self.button_stop_pressed = False
        self.button_start_pressed = False
        self.unit_state = "ml"
        self.state_table = True
        self.button_yes = False
        self.button_no = False
        self.button_same_yes = False
        self.button_same_no = False
        self.button_delete_yes = False
        self.button_delete_no = False
        self.button_ok = False
        self.entry_state = True

        # Externí widgety
        self.scroll_listbox = None
        self.keyboard = None
        self.start_window = None
        self.end_window = None
        self.same_dest = None
        self.delete_window = None
        self.settings = None

        # Nastavení horní lišty (vyhledávání, tlačítka)
        self.create_top_bar()

        # Nastavení hlavního obsahu okna
        self.create_main_content()

    def start_inventory(self):
        """Vytvoří (nebo znovu zobrazí) okno StartWindow."""
        if self.start_window is None or not self.start_window.winfo_exists():
            self.start_window = StartWindow(self)
        else:
            self.start_window.deiconify()
    # -----------------------------------------------
    # Metoda pro nastavení horní lišty
    # -----------------------------------------------
    def create_top_bar(self):
        # Vstupní pole
        self.entry = tk.Entry(self.frame_top, font=("Arial", 20), relief="flat", highlightthickness=1, fg="grey")
        self.text = "Zadej název nebo čárový kód produktu"
        self.entry.insert(0, self.text)
        self.entry.bind("<Button-1>", self.entry_event)
        self.entry.grid(column=0, row=0, padx=10, pady=10, sticky="sew")

        # Ikona lupa v Canvasu
        image_lupa = Image.open("Images/Icons/image5727.png").resize((38, 38))
        self.xxxx = ImageTk.PhotoImage(image_lupa)
        self.canvas_lupa = tk.Canvas(self.frame_top, height=46, width=46, bg="white", highlightthickness=0)
        self.canvas_lupa.create_image(27, 23, image=self.xxxx)
        self.canvas_lupa.bind("<Button-1>", self.button_event_search)
        self.canvas_lupa.grid(column=0, row=0, padx=18, sticky="e")

        # Tlačítko "Jednotka"
        image_unit = Image.open("Images/Icons/cubes_black.png").resize((40, 40))
        self.imageTk_settings = ImageTk.PhotoImage(image_unit)
        self.button_unit = tk.Button(self.frame_top, image=self.imageTk_settings, relief="flat",
                                     command=self.button_event_unit)
        self.button_unit.grid(column=2, row=0, padx=10)

        # Tlačítko "Tabulka"
        image_table = Image.open("Images/Icons/table2.png").resize((40, 40))
        self.imageTk_table = ImageTk.PhotoImage(image_table)
        self.button_table = tk.Button(self.frame_top, image=self.imageTk_table, relief="flat",
                                      command=self.button_event_table)
        self.button_table.grid(column=1, row=0, padx=10)

        # Tlačítko "Nastavení"
        image_settings = Image.open("Images/Icons/settings_black.png").resize((40, 40))
        self.xxx = ImageTk.PhotoImage(image_settings)
        self.button_settings = tk.Button(self.frame_top, image=self.xxx, relief="flat",
                                         command=self.button_event_settings)
        self.button_settings.grid(column=3, row=0, padx=10)

    # -----------------------------------------------
    # Metoda pro vytvoření hlavního obsahu okna
    # -----------------------------------------------
    def create_main_content(self):
        # Popisky
        self.label_proces = tk.Label(self.frame_main, font=("Arial", 20),
                                     text="Proces: Naskenuj EAN kód")
        self.label_proces.grid(column=1, columnspan=2, row=0, sticky="w")

        self.label_name = tk.Label(self.frame_main, font=("Arial", 20), text="Název:")
        self.label_name.grid(column=1, columnspan=2, row=1, sticky="w")

        self.label_weight = tk.Label(self.frame_main, font=("Arial", 20), text="Hmotnost:")
        self.label_weight.grid(column=1, row=2, sticky="s")

        self.label_weight_unit = tk.Label(self.frame_main, font=("Arial", 36, "bold"), text="0,0 g")
        self.label_weight_unit.grid(column=1, row=3)

        self.label_max_volume = tk.Label(self.frame_main, font=("Arial", 20), text="Max. objem:")
        self.label_max_volume.grid(column=2, row=2, sticky="s")

        self.label_max_volume_unit = tk.Label(self.frame_main, font=("Arial", 36, "bold"), text="0,0 l")
        self.label_max_volume_unit.grid(column=2, row=3)

        self.label_residual_volume = tk.Label(self.frame_main, font=("Arial", 20),
                                              text="Zbytkový objem:")
        self.label_residual_volume.grid(column=1, row=4, sticky="s", rowspan=2, pady=50)

        self.label_residual_volume_unit = tk.Label(self.frame_main, font=("Arial", 60, "bold"), text="0,0 ml")
        self.label_residual_volume_unit.grid(column=1, pady=20, row=5, rowspan=2)

        # Canvas + Treeview
        self.canvas_distillate = tk.Canvas(self.frame_main, bg="white", width=350, highlightthickness=0)
        self.canvas_distillate.grid(column=0, padx=10, pady=10, row=0, rowspan=7, sticky="nswe")
        self.frame_canvas = tk.Frame(self.canvas_distillate)
        self.frame_canvas.grid(row=0, column=0, sticky="nsew")

        # Tabulka
        self.treeview = ttk.Treeview(self.frame_canvas, columns=("Název", "Množství"), show="headings", height=12)
        self.treeview.heading("Název", text="Název")
        self.treeview.heading("Množství", text="Množství")
        self.treeview.column("Název", width=355, stretch=True)

        style_treeview = ttk.Style()
        style_treeview.configure("Treeview", font=("Helvetica", 30), rowheight=40, relief="solid", borderwidth=1)
        style_treeview.map("Treeview", background=[("selected", "white")], foreground=[("selected", "black")])
        style_treeview.configure("Treeview.Heading", font=("Arial", 20, "bold"), relief="solid", borderwidth=1)

        self.treeview.grid(row=0, column=0, sticky="nsew")
        self.treeview.bind("<ButtonPress-1>", self.on_treeview_press)
        self.treeview.bind("<B1-Motion>", self.on_treeview_motion)
        self.treeview.bind("<ButtonRelease-1>", self.on_treeview_release)

        # Scrollbar
        self.scrollbar = tk.Scrollbar(self.frame_canvas, orient="vertical", command=self.treeview.yview, width=20)
        self.treeview.configure(yscrollcommand=self.scrollbar.set)
        self.scrollbar.grid(row=0, column=1, sticky="ns")

        self.frame_canvas.update_idletasks()
        self.canvas_distillate.config(scrollregion=self.canvas_distillate.bbox("all"))
        self.frame_canvas.bind("<Configure>", self.update_scrollregion)

        # Tlačítka pro smazání, +, -
        icon_del = Image.open("Images/Icons/trash.png").resize((40, 40))
        self.image_bt_del = ImageTk.PhotoImage(icon_del)
        self.bt_del = tk.Button(self.frame_canvas, image=self.image_bt_del, width=60, height=60,
                                relief="flat", command=self.delete_item_treeview)

        icon_minus = Image.open("Images/Icons/minus.png").resize((40, 40))
        self.image_bt_minus = ImageTk.PhotoImage(icon_minus)
        self.bt_minus = tk.Button(self.frame_canvas, image=self.image_bt_minus, width=60, height=60,
                                  relief="flat", command=self.minus_item_treeview)

        icon_plus = Image.open("Images/Icons/plus.png").resize((40, 40))
        self.image_bt_plus = ImageTk.PhotoImage(icon_plus)
        self.bt_plus = tk.Button(self.frame_canvas, image=self.image_bt_plus, width=60, height=60,
                                 relief="flat", command=self.plus_item_treeview)

        # Tlačítko "Ukončení inventury"
        self.button_stop = tk.Button(self.frame_main, text="Ukončení\ninventury", bg="red", font=("Arial", 36),
                                     relief="flat", command=self.button_event_stop,
                                     width=7, height=2)
        self.button_stop.grid(column=2, ipady=30, ipadx=10, padx=10, pady=10, row=4, rowspan=3, sticky="s")

        # Entry a label pro "ks" režim
        self.entry_quantity = tk.Entry(self.frame_main, font=("Arial", 20), relief="flat", highlightthickness=1, width=5)
        self.label_quantity = tk.Label(self.frame_main, font=("Arial", 20), text="ks")

        # Frame pro numerickou klávesnici
        self.frame_numpad = tk.Frame(self.frame_main, bg="black")
        self.frame_numpad.grid_columnconfigure("all", weight=1)
        self.frame_numpad.grid_rowconfigure("all", weight=1)
        self.init_numpad()

    # -----------------------------------------------
    # Metody pro Treeview
    # -----------------------------------------------
    def on_treeview_press(self, event):
        self.start_y = event.y

    def on_treeview_motion(self, event):
        if self.start_y is not None:
            delta_y = event.y - self.start_y
            self.treeview.yview_scroll(int(-1 * (delta_y / 5)), "units")
            self.start_y = event.y

    def on_treeview_release(self, event):
        self.start_y = None

    def update_treeview(self, name, value, unit, max_volume):
        """Vloží záznam do treeview a posune se na konec."""
        if unit == "ml":
            text_value = f"{value} ml"
        else:
            text_value = f"{value} ks"
        self.treeview.insert("", "end", values=(f"{name} ({max_volume} l)", text_value))
        last_item_id = self.treeview.get_children()[-1]
        self.treeview.see(last_item_id)

    def delete_item_treeview(self):
        selected_items = self.treeview.selection()
        for item in selected_items:
            self.treeview.delete(item)

    def plus_item_treeview(self):
        selected_item = self.treeview.selection()
        if not selected_item:
            return
        row = list(self.treeview.item(selected_item, "values"))
        number = int(row[1].split()[0])
        unit = row[1].split()[1]
        number += 1
        self.treeview.item(selected_item, values=(row[0], f"{number} {unit}"))

    def minus_item_treeview(self):
        selected_item = self.treeview.selection()
        if not selected_item:
            return
        row = list(self.treeview.item(selected_item, "values"))
        number = int(row[1].split()[0])
        if number <= 1:
            return
        unit = row[1].split()[1]
        number -= 1
        self.treeview.item(selected_item, values=(row[0], f"{number} {unit}"))

    def update_scrollregion(self, event=None):
        self.canvas_distillate.config(scrollregion=self.canvas_distillate.bbox("all"))

    # -----------------------------------------------
    # Metody pro přepínání jednotek a zobrazení tabulky
    # -----------------------------------------------
    def button_event_unit(self):
        """Přepíná mezi režimem 'ml' a 'ks'."""
        if self.unit_state == "ml":
            self.unit_state = "ks"
            self.label_residual_volume_unit.grid_remove()
            self.label_residual_volume.grid_remove()
            self.label_weight_unit.grid_remove()
            self.label_weight.config(text="Počet:")

            self.entry_quantity.grid(column=1, row=3, sticky="w", padx=(90, 0), ipady=5)
            self.label_quantity.grid(column=1, row=3, sticky="e", padx=(0, 90))
            self.frame_numpad.place(x=435, y=290)
        else:
            self.unit_state = "ml"
            self.label_residual_volume_unit.grid()
            self.label_residual_volume.grid()
            self.label_weight_unit.grid()
            self.label_weight.config(text="Hmotnost:")
            self.entry_quantity.delete(0, "end")
            self.entry_quantity.grid_remove()
            self.label_quantity.grid_remove()
            self.frame_numpad.place_forget()

    def button_event_table(self):
        """Přepíná mezi rozšířeným a omezeným režimem zobrazení tabulky."""
        if self.state_table:
            self.state_table = False
            self.canvas_distillate.config(width=1300)
            self.frame_main.grid_columnconfigure(1, minsize=0)
            self.button_unit.config(state="disabled")
            self.entry.config(state="disabled")
            self.canvas_lupa.config(bg="lightgrey")

            self.bt_del.grid(row=0, column=2, pady=(200, 0))
            self.bt_minus.grid(row=0, column=2)
            self.bt_plus.grid(row=0, column=2, pady=(0, 130))

            self.treeview.column("Množství", stretch=True)
            self.treeview.heading("Množství", text="Množství")
            style = ttk.Style()
            style.map("Treeview", background=[("selected", "#4a6984")], foreground=[("selected", "white")])
            if self.unit_state == "ks":
                self.frame_numpad.place_forget()
        else:
            self.state_table = True
            self.frame_main.grid_columnconfigure(1, minsize=288)
            self.canvas_distillate.config(width=350)
            self.button_unit.config(state="normal")
            self.entry.config(state="normal")
            self.canvas_lupa.config(bg="white")

            self.bt_del.grid_remove()
            self.bt_minus.grid_remove()
            self.bt_plus.grid_remove()

            self.treeview.column("Množství", width=0, stretch=False)
            self.treeview.heading("Množství", text="")
            style = ttk.Style()
            style.map("Treeview", background=[("selected", "white")], foreground=[("selected", "black")])
            if self.unit_state == "ks":
                self.frame_numpad.place(x=435, y=290)

    # -----------------------------------------------
    # Metody pro vyhledávání a nastavení
    # -----------------------------------------------
    def button_event_search(self, event=None):
        """Akce na ikonu lupy – v tuto chvíli jen ukončuje program (demo)."""
        quit()

    def button_event_settings(self):
        if self.settings and not self.settings.winfo_viewable():
            self.settings.deiconify()
        elif not self.settings:
            self.settings = Settings(self)
        else:
            # Už je zobrazeno
            pass

    # -----------------------------------------------
    # Metody pro vstupní pole
    # -----------------------------------------------
    def entry_event(self, _event):
        """Zobrazení klávesnice a listboxu pro výběr položky."""
        if self.entry.cget('state') == 'disabled':
            return

        self.entry.configure(fg="black")

        # Klávesnice
        if self.keyboard is None:
            self.keyboard = Keyboard(self)
        else:
            self.keyboard.deiconify()

        # Listbox
        if self.scroll_listbox is None:
            self.scroll_listbox = ScrollListboxWindow(self)
            self.entry.delete("0", "end")
            self.scroll_listbox.checkk()
        elif not self.scroll_listbox.winfo_viewable():
            self.scroll_listbox.deiconify()
            self.entry.delete("0", "end")
            self.scroll_listbox.checkk()

    # -----------------------------------------------
    # Metody pro numpad (ks režim)
    # -----------------------------------------------
    def init_numpad(self):
        size = 40
        icon_check = Image.open("Images/Icons/checkmark-64.png").resize((size, size))
        self.icon_check_mark = ImageTk.PhotoImage(icon_check)

        # Tlačítka 1–9, 0, X, OK
        for i in range(9):
            button = tk.Button(self.frame_numpad, text=str(i + 1), font=("Arial", size),
                               command=lambda i=i: self.button_event_press(str(i + 1)))
            button.grid(row=i // 3, column=i % 3)
        btn_zero = tk.Button(self.frame_numpad, text="0", font=("Arial", size),
                             command=lambda: self.button_event_press("0"))
        btn_zero.grid(row=2, column=3)

        btn_x = tk.Button(self.frame_numpad, text="X", fg="red", font=("Arial", size),
                          command=lambda: self.button_event_press("X"))
        btn_x.grid(row=1, column=3)

        btn_ok = tk.Button(self.frame_numpad, image=self.icon_check_mark, compound="left",
                           command=lambda: self.button_event_press("OK"))
        btn_ok.grid(row=0, column=3, sticky="ewsn")

    def button_event_press(self, key):
        if key == 'X':
            self.entry_quantity.delete(0, "end")
        elif key == "OK":
            if self.entry_quantity.get() != "":
                self.button_ok = True
        else:
            if self.entry_quantity.get() == "" and key == "0":
                return
            self.entry_quantity.insert("end", key)

    # -----------------------------------------------
    # Metody pro ukončení inventury
    # -----------------------------------------------
    def button_event_stop(self):
        self.button_stop_pressed = True

    def end_inventory(self):
        if self.end_window and not self.end_window.winfo_viewable():
            self.end_window.deiconify()
            return
        if not self.end_window:
            self.end_window = EndInventoryWindow(self)

    # -----------------------------------------------
    # Metoda pro vykreslení obrázku do canvasu
    # -----------------------------------------------
    def update_image(self, original_image):
        new_height = self.canvas_distillate.winfo_height()
        orig_w, orig_h = original_image.size
        ratio = new_height / orig_h
        new_width = int(orig_w * ratio)
        resize_image = original_image.resize((new_width, new_height))

        self.image_alcohol = ImageTk.PhotoImage(resize_image)
        self.canvas_id = self.canvas_distillate.create_image(self.canvas_distillate.winfo_width() // 2,
                                                             self.canvas_distillate.winfo_height() // 2,
                                                             image=self.image_alcohol, anchor='center')

# -----------------------------------------------
# Třída klávesnice
# -----------------------------------------------
class Keyboard(tk.Toplevel):
    def __init__(self, root: GUI):
        super().__init__(root)
        self.root = root
        self.geometry("1024x340+0+260")  # Posun klávesnice do spodní části
        self.overrideredirect(True)
        self.init_keyboard()

    def init_keyboard(self):
        def press(key):
            if key == "ENTER":
                pass
            elif key == "DEL":
                current_text = self.root.entry.get()
                self.root.entry.delete(0, tk.END)
                self.root.entry.insert(0, current_text[:-1])
                if self.root.scroll_listbox:
                    self.root.scroll_listbox.checkk()
            elif key == "Space":
                self.root.entry.insert(tk.END, " ")
                if self.root.scroll_listbox:
                    self.root.scroll_listbox.checkk()
            elif key == "CLOSE":
                self.withdraw()
                if self.root.scroll_listbox:
                    self.root.scroll_listbox.withdraw()
                self.root.entry.delete("0", "end")
                self.root.entry.configure(fg="grey")
                self.root.entry.insert("0", self.root.text)
                self.root.focus_set()
            else:
                self.root.entry.insert(tk.END, key)
                if self.root.scroll_listbox:
                    self.root.scroll_listbox.checkk()

        font_size = 20
        frame = tk.Frame(self)
        frame.pack(expand=True, fill="both")

        # Klávesy
        keys = [
            ['1', '2', '3', '4', '5', '6', '7', '8', '9', '0'],
            ['Q', 'W', 'E', 'R', 'T', 'Y', 'U', 'I', 'O', 'P'],
            ['A', 'S', 'D', 'F', 'G', 'H', 'J', 'K', 'L'],
            ['Z', 'X', 'C', 'V', 'B', 'N', 'M', 'DEL', 'ENTER', 'CLOSE'],
            ['Space']
        ]

        for row_keys in keys:
            row_frame = tk.Frame(frame)
            row_frame.pack(side='top', expand=True, fill='both')
            for key in row_keys:
                button = tk.Button(row_frame, text=key, font=("Helvetica", font_size),
                                   command=lambda k=key: press(k))
                button.pack(side='left', expand=True, fill='both', padx=3, pady=3)

# -----------------------------------------------
# Třída pro listbox s rolováním (vyhledávání)
# -----------------------------------------------
class ScrollListboxWindow(tk.Toplevel):
    def __init__(self, root: GUI):
        super().__init__(root)
        self.root = root
        self.geometry("940x200+10+60")
        self.overrideredirect(True)
        self.rowconfigure(0, weight=1)
        self.columnconfigure(0, weight=1)

        self.listbox = tk.Listbox(self, font=("Helvetica", 20))
        self.listbox.grid(sticky="new")
        # Po kliknutí na některou z položek se vybere a vrátí
        self.listbox.bind("<Double-Button-1>", self.on_select)

    def checkk(self):
        typed = self.root.entry.get()
        data = get_rows_by_name(typed)  # Vrací list tuplů
        self.listbox.delete(0, tk.END)

        for item in data:
            name = f"{item[0]}       {item[1]} l"
            self.listbox.insert(tk.END, name)

    def on_select(self, event=None):
        if not self.listbox.curselection():
            return
        index = self.listbox.curselection()
        full_text = self.listbox.get(index)
        # Rozdělení jména a objemu
        match = re.match(r"^(.*?)(\s+\d+(\.\d+)?\s+l)$", full_text)
        name = match.group(1).strip() if match else full_text.strip()

        self.root.entry.delete(0, "end")
        self.root.entry.configure(fg="grey")
        self.root.entry.insert(0, self.root.text)
        self.root.focus_set()

        # Schovat klávesnici i listbox
        self.withdraw()
        if self.root.keyboard:
            self.root.keyboard.withdraw()
        print(f"Vybráno: {name}")

# -----------------------------------------------
# Třída pro okno s nastavením
# -----------------------------------------------
class Settings(tk.Toplevel):
    def __init__(self, root: GUI):
        super().__init__(root)
        self.geometry("1024x600")
        self.overrideredirect(True)
        self.configure(background="#b2b2b2")

        self.btn_user = tk.Button(self, text="Uživatel", bg="gray", font=("Arial", 40),
                                  command=self.dummy_action, width=8)
        self.btn_user.grid(column=0, row=0)

        self.btn_db = tk.Button(self, text="Databáze", bg="gray", font=("Arial", 40),
                                command=self.dummy_action, width=8)
        self.btn_db.grid(column=0, row=1)

        self.btn_invent = tk.Button(self, text="Inventury", bg="gray", font=("Arial", 40),
                                    command=self.dummy_action, width=8)
        self.btn_invent.grid(column=0, row=2)

        self.btn_poweroff = tk.Button(self, text="Vypnout", bg="red", font=("Arial", 40),
                                      command=quit, width=8)
        self.btn_poweroff.grid(column=0, row=4)

        self.btn_back = tk.Button(self, text="Zpět", bg="gray", font=("Arial", 40),
                                  command=self.hide_settings)
        self.btn_back.place(x=850, y=490)

        self.rowconfigure("all", weight=1)
        self.columnconfigure("all", weight=1)

    def dummy_action(self):
        print("Zatím není implementováno.")

    def hide_settings(self):
        self.withdraw()

# -----------------------------------------------
# Třída pro závěrečné okno inventury
# -----------------------------------------------
class EndInventoryWindow(tk.Toplevel):
    def __init__(self, root: GUI):
        super().__init__(root)
        self.root = root
        self.geometry("1024x600")
        self.overrideredirect(True)
        self.configure(highlightbackground="#c58385")

        self.frame_end = tk.Frame(self)
        self.frame_end.grid(row=0, column=0, sticky="nsew")
        self.rowconfigure(0, weight=1)
        self.columnconfigure(0, weight=1)

        self.frame_end.rowconfigure(0, weight=1)
        self.frame_end.rowconfigure(1, weight=1)
        self.frame_end.rowconfigure(2, weight=1)
        self.frame_end.columnconfigure(0, weight=1)
        self.frame_end.columnconfigure(1, weight=1)
        self.frame_end.columnconfigure(2, weight=1)

        self.label_info = tk.Label(self.frame_end, text="Kdo vykonal inventuru?", font=("Arial", 36))
        self.label_info.grid(row=0, columnspan=3, pady=40)

        self.options_end_window = ["Máša", "Míša", "Eli", "Radovan", "Balada"]
        self.combobox_end_window = ttk.Combobox(self.frame_end, font=("Arial", 30),
                                                values=self.options_end_window)
        self.combobox_end_window.set("Vyberte vaše jméno")
        self.combobox_end_window.bind("<<ComboboxSelected>>", self.selected_end_window)
        self.combobox_end_window.bind("<Button-1>", self.open_combobox)
        self.combobox_end_window.grid(row=1, columnspan=3)

        self.button_yes = tk.Button(self.frame_end, text="Ukončit", bg="gray", font=("Arial", 36),
                                    width=7, command=self.button_event_yes)
        self.button_yes.grid(row=2, column=0, ipady=30, pady=70)

        self.button_del = tk.Button(self.frame_end, text="Vymazat", bg="gray", font=("Arial", 36),
                                    width=7, command=self.button_event_delete)
        self.button_del.grid(row=2, column=1, ipady=30, pady=70)

        self.button_no = tk.Button(self.frame_end, text="Zrušit", bg="gray", font=("Arial", 36),
                                   width=7, command=self.button_event_no)
        self.button_no.grid(row=2, column=2, ipady=30, pady=70)

    def selected_end_window(self, event):
        self.combobox_end_window.selection_clear()

    def open_combobox(self, event):
        event.widget.focus()
        event.widget.event_generate('<Down>')

    def button_event_yes(self):
        self.root.button_yes = True
        print("Inventura ukončena.")

    def button_event_no(self):
        self.root.button_no = True
        print("Inventura NEukončena (storno).")

    def button_event_delete(self):
        if not self.root.delete_window or not self.root.delete_window.winfo_viewable():
            self.root.delete_window = DeleteInventoryWindow(self.root)

# -----------------------------------------------
# Třída pro potvrzení smazání poslední inventury
# -----------------------------------------------
class DeleteInventoryWindow(tk.Toplevel):
    def __init__(self, root: GUI):
        super().__init__(root)
        self.root = root
        self.geometry("1024x600")
        self.overrideredirect(True)
        self.configure(highlightbackground="#c58385")

        self.frame_del = tk.Frame(self)
        self.frame_del.grid(row=0, column=0, sticky="nsew")
        self.rowconfigure(0, weight=1)
        self.columnconfigure(0, weight=1)

        self.frame_del.rowconfigure(0, weight=1)
        self.frame_del.rowconfigure(1, weight=1)
        self.frame_del.columnconfigure(0, weight=1)
        self.frame_del.columnconfigure(1, weight=1)

        self.label_del = tk.Label(self.frame_del, font=("Arial", 30),
                                  text="Opravdu chcete vymazat poslední inventuru?")
        self.label_del.grid(row=0, columnspan=2, pady=40)

        self.btn_yes = tk.Button(self.frame_del, text="Ano", bg="gray", font=("Arial", 36),
                                 width=7, command=self.delete_yes)
        self.btn_yes.grid(row=1, column=0, ipady=30, pady=70)

        self.btn_no = tk.Button(self.frame_del, text="Ne", bg="gray", font=("Arial", 36),
                                width=7, command=self.delete_no)
        self.btn_no.grid(row=1, column=1, ipady=30, pady=70)

    def delete_yes(self):
        self.root.button_delete_yes = True
        print("Poslední inventura vymazána.")
        self.withdraw()

    def delete_no(self):
        self.root.button_delete_no = True
        self.withdraw()

# -----------------------------------------------
# Spuštění aplikace
# -----------------------------------------------
if __name__ == "__main__":
    app = GUI()
    app.mainloop()

# -----------------------------------------------
# Třída úvodního okna inventury
# -----------------------------------------------
class StartWindow(tk.Toplevel):
    """Okno zobrazené na začátku inventury."""
    def __init__(self, root: "GUI"):
        super().__init__(root)
        self.geometry("1024x600")
        self.overrideredirect(True)
        label = tk.Label(self, text="Zahaj inventuru – naskenuj první EAN",
                         font=("Arial", 36))
        label.pack(expand=True)

        tk.Button(self, text="Zavřít", font=("Arial", 24),
                  command=self.withdraw).pack(pady=40)
