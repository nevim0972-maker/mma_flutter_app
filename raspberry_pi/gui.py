#!/usr/bin/python3
import tkinter as tk
from PIL import ImageTk, Image
import tkinter.ttk as ttk
from database3 import get_rows_by_name, get_current_inventory_items
from tkinter import font
import re

class GUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.geometry("1024x600")
        self.configure(
            highlightbackground="#c58385",
                     )
        self.attributes('-fullscreen', True)
        self.resizable(width=False, height=False) 
        default_bg_color = self.cget('background')
        print("Výchozí barva pozadí root okna je:", default_bg_color)
        
        self.rowconfigure(1, weight=1)
        self.columnconfigure(0, weight=1)

        self.frame1 = tk.Frame(self)

        self.label_proces = tk.Label(self.frame1)
        self.label_proces.configure(
            font="{} 20 {}",
            state="normal",
            text='Proces: Naskenuj EAN kód')
        self.label_proces.grid(column=1, columnspan=2, row=0, sticky="w")

        self.label_name = tk.Label(self.frame1)
        self.label_name.configure(
            font="{} 20 {}",
            text='Název:') #Název: Nivnice - Borovička průtahová
        self.label_name.grid(column=1, columnspan=2, row=1, sticky="w")

        self.label_weight = tk.Label(self.frame1)
        self.label_weight.configure(font="{} 20 {}", text='Hmotnost:')
        self.label_weight.grid(column=1, row=2, sticky="s")

        self.label_weight_unit = tk.Label(self.frame1)
        self.label_weight_unit.configure(font="{} 36 {bold}", text='0,0 g') #'2036 g'
        self.label_weight_unit.grid(column=1, row=3)


        self.label_max_volume = tk.Label(self.frame1)
        self.label_max_volume.configure(
            font="{} 20 {}",
            text='Max. objem:')
        self.label_max_volume.grid(column=2, row=2, sticky="s")

        self.label_max_volume_unit = tk.Label(self.frame1)
        self.label_max_volume_unit.configure(font="{} 36 {bold}", text='0,0 l') #'0,7 l'
        self.label_max_volume_unit.grid(column=2, row=3)

        self.label_residual_volume = tk.Label(self.frame1)
        self.label_residual_volume.configure(
            font="{} 20 {}",
            justify="left",
            relief="flat",
            text='Zbytkový objem:')
        self.label_residual_volume.grid(column=1, row=4, sticky="s", rowspan=2, pady=50) #rowspan=2, pady=50

        self.label_residual_volume_unit = tk.Label(self.frame1)
        self.label_residual_volume_unit.configure(font="{} 60 {bold}", text='0,0 ml') #72 #'2048 ml'
        self.label_residual_volume_unit.grid(column=1, pady=20, row=5, rowspan=2)

        #NOTE:Canvas---------------------------------------------------------------------------------------------------------
        # CELÁ PROBLEMATIKA VRSTVENÍ PRVKŮ PRO TENTO PŘÍPADE JE VYSVĚTLENA VE ONE NOTE V SEKCI BAKALÁŘKA -> GRAFIKA 
        #Zde by se hodilo vložit frame a do něj canvas() a scrollbar a nebo naopak do canvasu vložit frame a scrollbar
        #Frame by nám umožnil rozmístění prvku pomocí gridu a canvas pro scrollování(ve framu se scrollovat očividně nedá)
        #!! OBRÁZEK SE DÁ ZOBRAZIT POUZE V CANVASU/LABELU/TLAČÍTKU, NE V FRAMU !!
        self.canvas_distillate = tk.Canvas(self.frame1)
        self.canvas_distillate.configure(background="white", width=350, highlightthickness=0) #background="#c0c0c0"
        self.canvas_distillate.grid_propagate(False)
        self.canvas_distillate.grid_columnconfigure(0, weight=1)
        self.canvas_distillate.grid_rowconfigure(0, weight=1)
        self.canvas_distillate.grid(
            column=0,
            padx=10,
            pady=10,
            row=0,
            rowspan=7,
            sticky="nswe") #sticky="nsew"
        
        #self.frame_canvas = tk.Frame(self.canvas_distillate, bg="red")
        #self.frame_canvas.grid_columnconfigure(0, weight=1)
        #self.frame_canvas.grid_rowconfigure(0, weight=1)
        ##self.frame_canvas.grid(row=0, column=0, sticky="nsew")
#
        ##self.frame_id = self.canvas_distillate.create_window(0, 0, window=self.frame_canvas, anchor="nw")
#
        #self.treeview = ttk.Treeview(self.frame_canvas, columns="Název", show="headings", height=12) #self.treeview = ttk.Treeview(self.canvas_distillate, columns=("Název", "Objem"), show="headings", height=100)
        #self.treeview.heading("Název", text="Název")
        ##self.treeview.heading("Objem", text="Objem")
        ##self.treeview.column("Objem", width=91)
        ## nejde použít width=self.canvas_distillate.winfo_width() -> vrací velikost 1px
        ##self.treeview.column("Název") #width=377(šířka canvasu) width=355(scrollbar)
        ##print("šířka: " + str(self.canvas_distillate.winfo_width()))
        #style_treeview = ttk.Style()
        ## Nelze kombinovat .configure a .map
        #style_treeview.configure("Treeview", font=("Helvetica", 30), rowheight=40, relief="flat", borderwidth=0)
        #style_treeview.map("Treeview", background=[("selected", "white")], foreground=[("selected", "black")])
        #style_treeview.configure("Treeview.Heading", font=("Arial", 20, "bold"), relief="solid", borderwidth=1)
        #self.treeview.grid(row=0, column=0, sticky="nsew")
#
        ##self.treeview_id = self.canvas_distillate.create_window((self.canvas_distillate.winfo_width()//2), (self.canvas_distillate.winfo_height()//2), window=self.treeview, anchor="nw")
        ##self.treeview_id = self.canvas_distillate.create_window((self.canvas_distillate.winfo_width()), (self.canvas_distillate.winfo_height()), window=self.treeview, anchor="nw")
        #
        #self.scrollbar = tk.Scrollbar(self.frame_canvas, orient="vertical", command=self.treeview.yview, width=20) #width=20
        #self.treeview.configure(yscrollcommand=self.scrollbar.set)
        #self.treeview.grid(row=0, column=1, sticky="nsew")
#
        #self.canvas_distillate.create_window((0, 0), window=self.frame_canvas, anchor="nw")
#
        ##self.scrollbar_id = self.canvas_distillate.create_window((self.canvas_distillate.winfo_width()//2), (self.canvas_distillate.winfo_height()//2), window=self.scrollbar, anchor="se")
        ##self.scrollbar_id = self.canvas_distillate.create_window(377, 33, window=self.scrollbar, anchor="ne", height=480) #height=self.canvas_distillate.winfo_height() zde nefunguje -> vrátí 1px
        ##self.frame_canvas.config(scrollregion=self.frame_canvas.bbox("all"))
        #
        ## Variables to store the initial click position
        #self.start_y = None
        ## Bind mouse events to the Treeview
        #self.treeview.bind("<ButtonPress-1>", self.on_treeview_press)
        #self.treeview.bind("<B1-Motion>", self.on_treeview_motion)
        #self.treeview.bind("<ButtonRelease-1>", self.on_treeview_release)
#
        ##self.canvas_distillate.update_idletasks()
#
        ##self.image_destillate
#
        ##self.update_idletasks()
        ##width = self.canvas_distillate.winfo_width() #352 px
        ##height = self.canvas_distillate.winfo_height() #293 px
        ##print(f"Canvas width: {width}px, height: {height}px")

        #-----------------------------------------------------------------------

        # Frame inside Canvas
        self.frame_canvas = tk.Frame(self.canvas_distillate)
        self.frame_canvas.rowconfigure(0, weight=1)
        self.frame_canvas.columnconfigure(0, weight=1)
        self.frame_canvas.grid(row=0, column=0, sticky="nsew")
        #self.canvas_window = self.canvas_distillate.create_window((0, 0), window=self.frame_canvas, anchor="nw")

        # Treeview
        self.treeview = ttk.Treeview(self.frame_canvas, columns=("Název", "Množství"), show="headings", height=12) #height = počet řádku k zobrazení
        self.treeview.heading("Název", text="Název")
        self.treeview.heading("Množství", text="Množství")
        # Zde nastavíme šířku na pevno jen pro první zobrazení(dále je šířka dynamicky upravována pomocí metody "button_event_table"), protože se nám tabulka vykreslí dříve než je do framu umístěn scrollbar, proto ho treeview zaignoruje a vykreslíse až po konec canvasu
        # Update komentáře výše: ne nevím jak to funguje ve zmíněné funkci pracuji jen se sloupcem Množství a ne název, který se zobrazuje špatně při prvním zobrazení(spuštění), pokud tedy nenastavím šířku na pevno
        self.treeview.column("Název", width=355, stretch=True) #355 #450
        self.style_treeview = ttk.Style()
        # Výchozí nastavení stylu
        self.style_treeview.configure("Treeview", font=("Helvetica", 30), rowheight=40, relief="solid", borderwidth=1)
        # Nastavení stylu na základě stavu
        # Nastavuje barvu pro vybraný řádek
        self.style_treeview.map("Treeview", background=[("selected", "white")], foreground=[("selected", "black")])
        self.style_treeview.configure("Treeview.Heading", font=("Arial", 20, "bold"), relief="solid", borderwidth=1)
        self.treeview.grid(row=0, column=0, sticky="nsew")
        # Variables to store the initial click position
        self.start_y = None
        # Bind mouse events to the Treeview
        self.treeview.bind("<ButtonPress-1>", self.on_treeview_press)
        self.treeview.bind("<B1-Motion>", self.on_treeview_motion)
        self.treeview.bind("<ButtonRelease-1>", self.on_treeview_release)

        # Scrollbar inside the Frame
        self.scrollbar = tk.Scrollbar(self.frame_canvas, orient="vertical", command=self.treeview.yview, width=20)
        self.treeview.configure(yscrollcommand=self.scrollbar.set)
        self.scrollbar.grid(row=0, column=1, sticky="nse") #ns

        # Update Canvas Scrollregion
        self.frame_canvas.update_idletasks()  # Ensures geometry is updated before setting scrollregion
        self.canvas_distillate.config(scrollregion=self.canvas_distillate.bbox("all"))

        # Bind resize event to update scrollregion
        self.frame_canvas.bind("<Configure>", self.update_scrollregion)

        # Buttons inside the Frame (+,-,del)
        image = Image.open("Images/Icons/trash.png")
        image_resize = image.resize((40,40))
        self.image_bt_del = ImageTk.PhotoImage(image_resize)
        self.bt_del = tk.Button(self.frame_canvas, relief="flat", image=self.image_bt_del, width=60, height=60, command=self.delete_item_treeview) #Zde místo šířky/výšky by se dalo nastavit šířka sloupce ve framu
        image = Image.open("Images/Icons/minus.png")
        image_resize = image.resize((40,40))
        self.image_bt_minus = ImageTk.PhotoImage(image_resize)
        self.bt_minus = tk.Button(self.frame_canvas, relief="flat", image=self.image_bt_minus, width=60, height=60, command=self.minus_item_treeview) #font=("Courier", 50, "bold")
        image = Image.open("Images/Icons/plus.png")
        image_resize = image.resize((40,40))
        self.image_bt_plus = ImageTk.PhotoImage(image_resize)
        self.bt_plus = tk.Button(self.frame_canvas, relief="flat", image=self.image_bt_plus, width=60, height=60, command=self.plus_item_treeview) #Nutno nastavit individuální velikost písma, protože písmena jsou různě široká(v px) pro stejnou velikost a tím je i tlačítko různě široké

        #--------------------------------------------------------------------------------------------------------

        ## Scrollbar
        #self.scrollbar = tk.Scrollbar(self.frame1, orient="vertical", command=self.canvas_distillate.yview, width=20)
        #self.scrollbar.grid(row=0, column=2, sticky="ns")
        #self.canvas_distillate.configure(yscrollcommand=self.scrollbar.set)
#
        ## Frame inside Canvas
        #self.frame_canvas = tk.Frame(self.canvas_distillate, bg="red")
        #self.frame_canvas.grid_columnconfigure("all", weight=1)
        #self.frame_canvas.grid_rowconfigure("all", weight=1)
        #self.canvas_distillate.create_window((0, 0), window=self.frame_canvas, anchor="nw")
#
        ## Treeview
        #self.treeview = ttk.Treeview(self.frame_canvas, columns="Název", show="headings", height=12)
        #self.treeview.heading("Název", text="Název")
        #style_treeview = ttk.Style()
        #style_treeview.configure("Treeview", font=("Helvetica", 30), rowheight=40, relief="flat", borderwidth=1)
        #style_treeview.map("Treeview", background=[("selected", "white")], foreground=[("selected", "black")])
        #style_treeview.configure("Treeview.Heading", font=("Arial", 20, "bold"), relief="solid", borderwidth=1)
        #self.treeview.grid(row=0, column=0, sticky="nsew")
#
        ## Update Canvas Scrollregion
        #self.frame_canvas.update_idletasks()  # Ensures geometry is updated before setting scrollregion
        #self.canvas_distillate.config(scrollregion=self.canvas_distillate.bbox("all"))
#
        ## Bind resize event to update scrollregion
        #self.frame_canvas.bind("<Configure>", self.update_scrollregion)

        #--------------------------------------------------------------------------------------------------------

        self.button_stop = tk.Button(self.frame1)
        self.button_stop.configure(
            background="red", #"#29cb01"
            font="{} 36 {}", #36
            overrelief="flat",
            relief="flat",
            repeatdelay=0,
            command=self.button_event_stop,
            width=7, #7,5 -> 8 nebo 7 + ipadx=10
            height=2, #2
            text='Ukončení\ninventury')

        self.button_stop.grid(column=2, ipady=30, ipadx=10, padx = 10,pady=10, row=4, rowspan=3, sticky="s")
        self.button_stop_pressed: bool = False

        #self.size_of_button() #Zjištění velikosti tlačítka

        self.frame1.grid(column=0, row=1, sticky="nsew")
        self.frame1.rowconfigure("all", weight=1)
        self.frame1.columnconfigure("all", weight=1)
        #frame1.grid_rowconfigure(4, minsize=100)
        self.frame1.grid_columnconfigure(1, minsize=288) #300

        frame3 = tk.Frame(self)
        frame3.configure(height=200)

        #ENTRY
        self.entry = tk.Entry(frame3)
        self.entry.configure(font="{} 20 {}", relief="flat", highlightthickness=1, fg="grey", disabledbackground="lightgrey")
        self.text = 'Zadej název nebo čárový kód produktu'
        self.entry.delete("0", "end")
        self.entry.insert("0", self.text)
        self.entry.bind("<Button-1>", self.entry_event)
        self.entry.grid(column=0, ipady=5, padx=10, pady=10, row=0, sticky="sew")

        #Ikona ozubené kolečko
        self.imaagos = Image.open("Images/Icons/settings_black.png")
        self.jebe = self.imaagos.resize((40,40))
        self.xxx = ImageTk.PhotoImage(self.jebe)
        self.button_settings = tk.Button(frame3)
        self.button_settings.configure(
            #default="normal",
            #overrelief="flat",
            relief="flat",
            #takefocus=False,
            command= self.button_event_settings,
            image = self.xxx)
        self.button_settings.grid(column=3, padx=10, row=0)

        #Ikona lupa
        self.imaagoss = Image.open("Images/Icons/image5727.png")
        self.jebee = self.imaagoss.resize((38,38)) #38,38
        self.xxxx = ImageTk.PhotoImage(self.jebee)
        self.canvas2 = tk.Canvas(frame3)
        self.canvas2.configure(height=46, width=46, bg="white", highlightthickness=0) #canvas2.configure(height=47, width=47, bg="white", highlightthickness=0)
        self.canvas2.grid(column=0, padx=18, row=0, sticky="e") #canvas2.grid(column=0, padx=18, row=0, sticky="e")
        self.canvas2.create_image(27,23, image=self.xxxx) #27,23

        frame3.grid(column=0, row=0, sticky="new")
        frame3.rowconfigure(0, weight=1)
        frame3.columnconfigure(0, weight=1)


        self.canvas2.bind("<Button-1>", self.button_event_search)

        self.schedule_inventory_refresh()

        #Ikona ml/ks
        image_settings = Image.open("Images/Icons/cubes_black.png")
        image_settings_resize = image_settings.resize((40,40))
        self.imageTk_settings = ImageTk.PhotoImage(image_settings_resize)
        self.button_unit = tk.Button(frame3, image=self.imageTk_settings)
        self.button_unit.configure(
            #default="normal",
            #overrelief="flat",
            relief="flat",
            #takefocus=False,
            command= self.button_event_unit
            )
        self.button_unit.grid(column=2, padx=10, row=0)

        #Ikona tabulka
        image_settings = Image.open("Images/Icons/table2.png")
        image_settings_resize = image_settings.resize((40,40))
        self.imageTk_table = ImageTk.PhotoImage(image_settings_resize)
        self.button_table = tk.Button(frame3, image=self.imageTk_table)
        self.button_table.configure(
            #default="normal",
            #overrelief="flat",
            relief="flat",
            #takefocus=False,
            command= self.button_event_table
            )
        self.button_table.grid(column=1, padx=10, row=0)

        self.scroll_listbox: Scroll_listbox = None
        self.keyboard: Keyboard = None
        self.start_window: tk.Toplevel = None
        self.end_window: tk.Toplevel = None
        self.same_dest: tk.Toplevel = None
        self.delete_window: tk.Toplevel = None
        self.settings: tk.Frame = None

        self.button_start_pressed: bool = False
        self.button_yes: bool = False
        self.button_no: bool = False

        self.button_same_yes: bool = False
        self.button_same_no: bool = False

        self.button_delete_yes: bool = False
        self.button_delete_no: bool = False

        self.button_ok: bool = False

        self.entry_state: bool = True

        self.unit_state: str = "ml"
        self.state_table: bool = True

        self.canvas_id:int = None


        self.entry_quantity = tk.Entry(self.frame1, font="{} 20 {}", relief="flat", highlightthickness=1, width=5)
        self.label_quantity = tk.Label(self.frame1, font="{} 20 {}", text="ks")  

        #Frame pro numerickou klávesnici
        self.frame4 = tk.Frame(self.frame1, bg="black")
        self.frame4.grid_columnconfigure("all", weight=1)
        self.frame4.grid_rowconfigure("all", weight=1)
        self.numpad()
    
    def size_of_button(self):

        self.update_idletasks()
        button_width_px = self.button_stop.winfo_width()
        button_height_px = self.button_stop.winfo_height()

        print(f"Button width (px): {button_width_px}")
        print(f"Button height (px): {button_height_px}")

        button_font = font.Font(font=self.button_stop.cget("font"))
        char_width_px = button_font.measure("W")  # Šířka jednoho znaku
        char_height_px = button_font.metrics("linespace")  # Výška řádku

        print(f"Char width (px): {char_width_px}")
        print(f"Char height (px): {char_height_px}")

        char_width = button_width_px // char_width_px
        char_height = button_height_px // char_height_px

        print(f"Button width (chars): {char_width}")
        print(f"Button height (rows): {char_height}")    

    def button_event_search(self, event=None):
        quit()

#NUMPAD
    #vytvořím třídu numpad a bude dědit jenom parenta a z něho vytáhnu frame4
    def numpad(self):
        size = 40
        
        imaagos = Image.open("Images/Icons/checkmark-64.png")
        jebe = imaagos.resize((size,size))
        self.icon_check_mark = ImageTk.PhotoImage(jebe)

        #Na šířku - 4 sloupce, 3 řádky
        for i in range(0, 9):
            button = tk.Button(self.frame4, text=str(i+1), font=("", size,""), command= lambda i=i: self.button_event_press(i+1))
            button.grid(row=(i)//3, column=(i)%3)
        button = tk.Button(self.frame4, text="0", font=("", size,""), command= lambda i='0': self.button_event_press(i))
        button.grid(row=2, column=3)
        button = tk.Button(self.frame4, text="X", font=("", size,""), fg="red", command= lambda i='X': self.button_event_press(i))
        button.grid(row=1, column=3)
        button = tk.Button(self.frame4, image=self.icon_check_mark, compound="left", command= lambda i='OK': self.button_event_press(i)) #compound="left"
        button.grid(row=0, column=3, sticky="ewsn")   
    
    def button_event_press(self, key):
        
        if key == 'X':
            self.entry_quantity.delete(0, "end")
        elif key == "OK":
            if self.entry_quantity.get() != "":
                self.button_ok = True
        else:
            #print("hodnota entry: " + self.entry_quantity.get())
            if self.entry_quantity.get() == "" and key == "0":
                return
            self.entry_quantity.insert("end", key)

#TLAČÍTKA HORNÍ LIŠTY

    def button_event_unit(self):

        if self.unit_state == "ml":
            self.unit_state = "ks"
            self.label_residual_volume_unit.grid_remove()
            self.label_residual_volume.grid_remove()
            self.label_weight_unit.grid_remove()
            self.label_weight.configure(text="Počet:")

            self.entry_quantity.grid(column=1, row=3, sticky="w", padx=(90, 0), ipady = 5) #sticky="s"
            self.label_quantity.grid(column=1, row=3, sticky= "e", padx=(0, 90))#columnspan=2 ,padx=10, pady= 10

            #self.frame4.grid(column=1, row=6, sticky="s", pady=(0,12)) #rowspan=2 #sticky="s"
            self.frame4.place(x=435, y=290)
        
        elif self.unit_state == "ks":
            self.unit_state = "ml"
            self.label_residual_volume_unit.grid()
            self.label_residual_volume.grid()
            self.label_weight_unit.grid()
            self.label_weight.configure(text="Hmotnost:")
            self.entry_quantity.delete(0, "end")

            self.entry_quantity.grid_remove()
            self.label_quantity.grid_remove()
            #self.frame4.grid_remove()
            self.frame4.place_forget()

    def button_event_table(self):

        if self.state_table:
            self.state_table = False
            self.canvas_distillate.configure(width=1300)
            self.frame1.grid_columnconfigure(1, minsize=0) #Buňka ve které je label pro zobrazení zbytkového objemu je nastavena tak, aby neměnila svoji velikost pokud se změní samotný lábel, má tedy nastavenou min. šířku a tu musíme zrušit jinak se nám canvas neroztáhne(sekne se o buňku labelu)
            self.button_unit.configure(state="disable")
            self.entry.config(state="disable")
            self.canvas2.configure(bg="lightgrey")

            self.bt_del.grid(row=0, column=2, pady=(200,0))
            self.bt_minus.grid(row=0, column=2) #sticky="we"
            self.bt_plus.grid(row=0, column=2, pady=(0,130))
            
            self.treeview.column("Množství", stretch=True) #bez stretch=true se komplet neschová sloupec, ale bude videt tak na 20px
            self.treeview.heading("Množství", text="Množství")
            self.style_treeview.map("Treeview", background=[("selected", "#4a6984")], foreground=[("selected", "white")])
            #self.frame_canvas.update_idletasks()
            #self.canvas_distillate.update_idletasks()
            #self.canvas_window = self.canvas_distillate.create_window((0, 0), window=self.frame_canvas, anchor="nw")
            if self.unit_state == "ks":
                self.frame4.place_forget()
        else:
            self.state_table = True
            self.frame1.grid_columnconfigure(1, minsize=288)
            self.canvas_distillate.configure(width=350)
            self.button_unit.configure(state="normal")
            self.entry.config(state="normal")
            self.canvas2.configure(bg="white")

            self.bt_del.grid_remove()
            self.bt_minus.grid_remove()
            self.bt_plus.grid_remove()

            self.treeview.column("Množství", width=0, stretch=False)
            self.treeview.heading("Množství", text="")
            self.style_treeview.map("Treeview", background=[("selected", "white")], foreground=[("selected", "black")])
            #self.treeview.grid(fill="both", expand=True)
            if self.unit_state == "ks":
                self.frame4.place(x=435, y=290)

    def button_event_settings(self):
        #exit()

        if self.settings != None:
            if self.start_window.winfo_viewable() == False: #False = Okno je schované
                self.start_window.deiconify()
            return

        self.settins = Settings(self)


#TREEVIEW

    # Function to start scrolling
    def on_treeview_press(self, event):
        self.start_y = event.y

    # Function to perform scrolling
    def on_treeview_motion(self, event):
        if self.start_y is not None:
            delta_y = event.y - self.start_y
            self.treeview.yview_scroll(int(-1 * (delta_y / 5)), "units") #(delta_y / x) - čím menší je x, tím citlivější/rychlejší je scrollování
            self.start_y = event.y

    # Function to stop scrolling
    def on_treeview_release(self, event):
        self.start_y = None

    def update_treeview(self, aName, aValue, aState, aMax_V):
        
        if aState == "ml":
            self.treeview.insert("", "end", values=(aName + " (" + str(aMax_V) + " l)", str(aValue) + " ml"))
        else:
            self.treeview.insert("", "end", values=(aName + " (" + str(aMax_V) + " l)", str(aValue) + " ks"))
        
        # Za argumentem aName musí být čárka, jinak to bude chápat jako string a ne pole(požadovaný argument).. je to retardované, ale musí to tak být
        #self.treeview.insert("", "end", values=(aName,))
        # Získání ID posledního přidaného prvku
        last_item_id = self.treeview.get_children()[-1]    
        # Posunutí na poslední prvek - bez tohoto by se treeview automaticky neposunulo na poslední prvek a musel bych pokáždé scrollovat
        self.treeview.see(last_item_id)

    def refresh_inventory_treeview(self):
        inventory_items = get_current_inventory_items()
        self.treeview.delete(*self.treeview.get_children())
        for name, value, unit in inventory_items:
            self.treeview.insert("", "end", values=(name, f"{value} {unit}"))
        if self.treeview.get_children():
            self.treeview.see(self.treeview.get_children()[-1])

    def schedule_inventory_refresh(self):
        self.refresh_inventory_treeview()
        self.after(5000, self.schedule_inventory_refresh)

    def delete_item_treeview(self):
        selected_item = self.treeview.selection()  # Získá ID vybraného prvku/prvků
        if selected_item:
            for item in selected_item:
                self.treeview.delete(item)  # Odstraní vybraný prvek

    def plus_item_treeview(self):
        selected_item = self.treeview.selection()
        row:list[str] = list(self.treeview.item(selected_item, "values"))
        number:int = int(row[1].split()[0])
        # row                   -> ('Božkov', '28 ml')
        # row[1]                -> '28 ml'
        # row[1].split()        -> ('28', 'ml')
        # row[1].split()[0]     -> '28'
        number = str(number + 1)
        unit:str = row[1].split()[1]
        # row[1].split()[1]     -> 'ml'
        self.treeview.item(selected_item, values=(row[0], f"{number} {unit}"))
        # f"{number} {unit}" -> 29 ml
        # f"{number}{unit}" -> 29ml

    def minus_item_treeview(self):
        selected_item = self.treeview.selection()
        row:list[str] = list(self.treeview.item(selected_item, "values"))
        number:int = int(row[1].split()[0])
        if number <= 1:
            return
        # row                   -> ('Božkov', '28 ml')
        # row[1]                -> '28 ml'
        # row[1].split()        -> ('28', 'ml')
        # row[1].split()[0]     -> '28'
        number = str(number - 1)
        unit:str = row[1].split()[1]
        # row[1].split()[1]     -> 'ml'
        self.treeview.item(selected_item, values=(row[0], f"{number} {unit}"))
        # f"{number} {unit}" -> 27 ml
        # f"{number}{unit}" -> 27ml

#SCROLLBAR

    def update_scrollregion(self, event=None):
        """Update the scroll region to fit the contents of the canvas."""
        self.canvas_distillate.config(scrollregion=self.canvas_distillate.bbox("all"))

#ENTRY

    def entry_event(self, _event):

        if self.entry.cget('state') == 'disabled':
           return

        self.entry.configure(fg="black")

        if self.keyboard == None:
            self.keyboard = Keyboard(self)
        else:
            self.keyboard.deiconify()

        
        if self.scroll_listbox == None:
            self.scroll_listbox = Scroll_listbox(self)
            self.entry.delete("0", "end")
            self.scroll_listbox.checkk()
        elif self.scroll_listbox.winfo_viewable() == False:
            self.scroll_listbox.deiconify()
            self.entry.delete("0", "end")
            self.scroll_listbox.checkk()


#ZAČÁTEK INVENTURY

    def button_event_start(self):
        self.button_start_pressed = True

    def start_inventory(self):

        self.start_window = tk.Toplevel(self)
        self.start_window.geometry("1024x600")
        self.start_window.title("START")
        self.start_window.configure(
            highlightbackground="#c58385",
                     )
        self.start_window.overrideredirect(True)

        self.frame = tk.Frame(self.start_window)
        self.start_window.grid_rowconfigure(0, weight=1)
        self.start_window.grid_columnconfigure(0, weight=1)
        self.frame.grid_rowconfigure(0, weight=1)
        self.frame.grid_columnconfigure(0, weight=1)
        self.frame.grid()
        #self.frame.grid(sticky="nsew")

        self.button = tk.Button(self.frame)
        self.button.configure(
            background="#29cb01",
            font="{} 36 {}", #36
            overrelief="flat",
            relief="flat",
            repeatdelay=0,
            command=self.button_event_start,
            text='Spuštění\ninventury')
        self.button.grid(row=0, column=0, ipady=30)

        self.button_settings2 = tk.Button(self.start_window)
        #frame není roztáhlý přes celou obrazovku, ale je stejně velký jak start tlačítko, proto je setting tlačítko umístěn na TopLevel úrovni
        self.button_settings2.configure(
            #default="normal",
            #overrelief="flat",
            relief="flat",
            #takefocus=False,
            command= self.button_event_settings,
            #text="asdadasd"
            image = self.xxx
            )
        self.button_settings2.place(x=968, y=11)

#KONEC INVENTURY

    def button_event_stop(self):
        self.button_stop_pressed = True

    def end_inventory(self):
        if self.end_window != None:
            #print("okno bylo už vytvořeno")
            if self.end_window.winfo_viewable() == False: #False = Okno je schované
                print("Deiconify okna")
                self.end_window.deiconify()
            return

        self.end_window = tk.Toplevel(self)
        self.end_window.geometry("1024x600")
        self.end_window.title("END")
        self.end_window.configure(
            highlightbackground="#c58385",
                     )
        self.end_window.overrideredirect(True)

        self.frame_end_window = tk.Frame(self.end_window)
        self.end_window.grid_rowconfigure(0, weight=1)
        self.end_window.grid_columnconfigure(0, weight=1)
        self.frame_end_window.grid_rowconfigure(0, weight=1)
        self.frame_end_window.grid_rowconfigure(1, weight=1)
        self.frame_end_window.grid_rowconfigure(2, weight=1)
        self.frame_end_window.grid_columnconfigure(0, weight=1)
        self.frame_end_window.grid_columnconfigure(1, weight=1)
        self.frame_end_window.grid_columnconfigure(2, weight=1)
        self.frame_end_window.grid()
        #self.frame.grid(sticky="nsew")

        self.button_end_window_yes = tk.Button(self.frame_end_window)
        self.button_end_window_yes.configure(
            background="gray",
            font="{} 36 {}", #36
            overrelief="flat",
            relief="flat",
            repeatdelay=0,
            command=self.button_event_yes,
            width=7,
            text='Ukončit') #Ukončit / Ukončit a vytisknout
        self.button_end_window_yes.grid(row=2, column=0, ipady=30, pady=70) #ipadx= 30

        self.button_end_window_delete = tk.Button(self.frame_end_window)
        self.button_end_window_delete.configure(
            background="gray",
            font="{} 36 {}", #36
            overrelief="flat",
            relief="flat",
            repeatdelay=0,
            command=self.button_event_delete,
            width=7,
            text='Vymazat') #Vymazat / Vymazat a ukončit
        self.button_end_window_delete.grid(row=2, column=1, ipady=30, pady=70) #ipadx=40
                
        self.button_end_window_no = tk.Button(self.frame_end_window)
        self.button_end_window_no.configure(
            background="gray",
            font="{} 36 {}", #36
            overrelief="flat",
            relief="flat",
            repeatdelay=0,
            command=self.button_event_no,
            width=7,
            text='Zrušit') #Zrušit / Zrušit a pokračovat
        self.button_end_window_no.grid(row=2, column=2, ipady=30, pady=70) #ipadx=40

        self.label_end_window = tk.Label(self.frame_end_window, width=100)
        self.label_end_window.configure(text="Kdo vykonal inventuru?", font="{} 36 {}") #text="Opravdu chcete ukončit inventuru?"
        self.label_end_window.grid(row=0, columnspan=3, pady=40)

        style = ttk.Style()
        style.theme_use('default')

        # Nastavení velikosti šipky (arrow)
        style.configure("TCombobox", arrowsize=44)
        #style.configure("TCombobox.Listbox", font=('Helvetica', 30))
        self.option_add('*TCombobox*Listbox*Font', ('Helvetica', 30))

        self.options_end_window = ["Máša", "Míša", "Eli", "Radovan", "Balada"]
        self.combobox_end_window = ttk.Combobox(self.frame_end_window, font="{} 30 {}" ,value = self.options_end_window)
        self.combobox_end_window.set("Vyberte vaše jméno")
        self.combobox_end_window.bind("<<ComboboxSelected>>", self.selected_end_window)
        self.combobox_end_window.bind("<Button-1>", self.open_combobox)
        self.combobox_end_window.grid(row=1, columnspan=3)

    def button_event_yes(self): #button_event_yes - lepší, at není stejný název pro funkci a promenou
        self.button_yes = True

    def button_event_no(self):
        self.button_no = True

    def button_event_delete(self):
        if self.delete_window != None:
            #print("okno bylo už vytvořeno")
            if self.delete_window.winfo_viewable() == False: #False = Okno je schované
                print("Deiconify okna")
                self.delete_window.deiconify()
            return

        self.delete_window = tk.Toplevel(self)
        self.delete_window.geometry("1024x600")
        self.delete_window.title("END")
        self.delete_window.configure(
            highlightbackground="#c58385",
                     )
        self.delete_window.overrideredirect(True)

        self.frame_delete_window = tk.Frame(self.delete_window)
        self.delete_window.grid_rowconfigure(0, weight=1)
        self.delete_window.grid_columnconfigure(0, weight=1)
        self.frame_delete_window.grid_rowconfigure(0, weight=1)
        self.frame_delete_window.grid_rowconfigure(1, weight=1)
        self.frame_delete_window.grid_columnconfigure(0, weight=1)
        self.frame_delete_window.grid_columnconfigure(1, weight=1)
        self.frame_delete_window.grid()
        #self.frame.grid(sticky="nsew")

        self.button_delete_window_yes = tk.Button(self.frame_delete_window)
        self.button_delete_window_yes.configure(
            background="gray",
            font="{} 36 {}", #36
            overrelief="flat",
            relief="flat",
            repeatdelay=0,
            command=self.button_event_delete_yes,
            width=7,
            text='Ano') #Ukončit / Ukončit a vytisknout
        self.button_delete_window_yes.grid(row=1, column=0, ipady=30, pady=70) #ipadx= 30
                
        self.button_delete_window_no = tk.Button(self.frame_delete_window)
        self.button_delete_window_no.configure(
            background="gray",
            font="{} 36 {}", #36
            overrelief="flat",
            relief="flat",
            repeatdelay=0,
            command=self.button_event_delete_no,
            width=7,
            text='Ne') #Zrušit / Zrušit a pokračovat
        self.button_delete_window_no.grid(row=1, column=1, ipady=30, pady=70) #ipadx=40

        self.label_delete_window = tk.Label(self.frame_delete_window, width=100)
        self.label_delete_window.configure(text="Opravdu chcete vymazat poslední inventuru?", font="{} 30 {}") #text="Opravdu chcete ukončit inventuru?"
        self.label_delete_window.grid(row=0, columnspan=2, pady=40)

    def selected_end_window(self, event):
        # ↓ Odstraní označení u textu v comboboxu ↓
        self.combobox_end_window.selection_clear()

    #Combobox pro vybrání jména, kdo vykonal inventuru
    def open_combobox(self, event):
        # Varianta č.1
        event.widget.focus()
        event.widget.event_generate('<Down>')

        # Varianta č.2 - zpusobuje nekonečnou rekurzi = error!!
        #event.widget.event_generate('<Button-1>')

    def button_event_delete_yes(self):#VYMAZAT
        self.button_delete_yes = True
        #Vymazani posledni inevntury
        #self.delete_window.withdraw()

    def button_event_delete_no(self):#VYMAZAT
        self.button_delete_no = True
        #Vymazani posledni inevntury
        #self.delete_window.withdraw()

#STEJNÁ POLOŽKA

    def same_destillate(self):
        if self.same_dest != None:
            #print("okno bylo už vytvořeno")
            if self.same_dest.winfo_viewable() == False: #False = Okno je schované
                print("Deiconify okna")
                self.same_dest.deiconify()
            return

        self.same_dest = tk.Toplevel(self)
        self.same_dest.geometry("1024x600")
        self.same_dest.title("END")
        self.same_dest.configure(
            highlightbackground="#c58385",
                     )
        self.same_dest.overrideredirect(True)

        self.frame_same_dest = tk.Frame(self.same_dest)
        self.same_dest.grid_rowconfigure(0, weight=1)
        self.same_dest.grid_columnconfigure(0, weight=1)
        self.frame_same_dest.grid_rowconfigure(0, weight=1)
        self.frame_same_dest.grid_columnconfigure(0, weight=1)
        self.frame_same_dest.grid_columnconfigure(1, weight=1)
        self.frame_same_dest.grid()
        #self.frame.grid(sticky="nsew")

        self.button_same_dest_yes = tk.Button(self.frame_same_dest)
        self.button_same_dest_yes.configure(
            background="gray",
            font="{} 36 {}", #36
            overrelief="flat",
            relief="flat",
            repeatdelay=0,
            command=self.button_event_same_yes,
            text='Evidovat\nznovu') #Evidovat znovu / Evidovat a přidat / Evidovat a zachovat / Evidovat a ponechat
        self.button_same_dest_yes.grid(row=1, column=0, ipady=30,ipadx= 30, pady=70)

        #self.button_same_dest_no = tk.Button(self.frame_same_dest)
        #self.button_same_dest_no.configure(
        #    background="gray",
        #    font="{} 36 {}", #36
        #    overrelief="flat",
        #    relief="flat",
        #    repeatdelay=0,
        #    command=self.button_event_no,
        #    text='Nahradit') #Evidovat a nahradit #'Nahradit'
        #self.button_same_dest_no.grid(row=1, column=1, ipady=30, ipadx=40, pady=70)

        self.button_same_dest_no = tk.Button(self.frame_same_dest)
        self.button_same_dest_no.configure(
            background="gray",
            font="{} 36 {}", #36
            overrelief="flat",
            relief="flat",
            repeatdelay=0,
            command=self.button_event_same_no,
            text='Zrušit\nvýběr') #'Zrušit\nvýběr'
        self.button_same_dest_no.grid(row=1, column=2, ipady=30, ipadx=60, pady=70) #

        self.label_same_dest = tk.Label(self.frame_same_dest)
        self.label_same_dest.configure(text="Destilát již byl evidován", font="{} 36 {}") #"Destilát již byl evidován. Chcete jej?""Destilát již byl evidován. Chcete jej?"
        self.label_same_dest.grid(row=0, columnspan=3)

    def button_event_same_yes(self):
        self.button_same_yes = True

    def button_event_same_no(self):
        self.button_same_no = True

#VYKRESLENÍ OBRÁZKU
    def update_image(self, original_image):
        new_height = self.canvas_distillate.winfo_height()
        original_width, original_height = original_image.size
        podil = new_height / original_height
        new_width = original_width * podil
        resize_image = original_image.resize((int(new_width), new_height))

        self.image_alcohol = ImageTk.PhotoImage(resize_image)
        self.canvas_id = self.canvas_distillate.create_image(self.canvas_distillate.winfo_width()//2, self.canvas_distillate.winfo_height()//2, image=self.image_alcohol, anchor = 'center') #353, 431.5


class Keyboard(tk.Toplevel): #class Keyboard(tk.Frame) nevytvářet nový okno, ale frame: tk.Frame(root) nebo tk.Frame(parent)
    def __init__(self, root:GUI):
        super().__init__(root)
        #self.parent = parent
        self.root = root
        #self.geometry("1024x430+0+170")  # Nastavení rozměrů a pozice okna na spodní polovinu obrazovky
        sirka:int = 340 # šířka klávesnice
        rozdil:int = 600 - sirka #600 = šířka displeje
        self.geometry(f"1024x{sirka}+0+{rozdil}") # "1024 x self.sirka + 0 + self.rozdil"
        self.title("Key")
        self.overrideredirect(True)  # Odstraní vrchní lištu s tlačítky minimalizace, maximalizace a zavření

        # Inicializace klávesnice
        self.init_keyboard()

    def init_keyboard(self):
        # Funkce pro zachycení stisku klávesy
        # Tohle může fungovat jen díky konceptu uzávěrů (closures), protože normalně se funkce press(key) zahodí po dokonání nadřazené funkce 
        # -> init_keyboard(), ale lambda funkce do sebe uloží celé znění funkce press(key), takže přiřazení jenom názvu funkce jako parametr 
        # -> se říká callback function (uchovává si adresu na funkci) a lambda funkce si uchovává celé znění funkce
        def press(key):
            if key == "ENTER":
                pass  # Potvrzení vyhledávání nebo tu může být zavření klávesnice...uvidím
            elif key == "DEL":
                current_text = self.root.entry.get()
                new_text = current_text[:-1]  # Odstranění posledního znaku
                self.root.entry.delete(0, tk.END)  # Vymazání současného textu
                self.root.entry.insert(0, new_text)  # Vložení upraveného textu
                self.root.scroll_listbox.checkk()
            elif key == "Space":
                self.root.entry.insert(tk.END, " ")
            elif key == "CLOSE":
                self.wm_withdraw()
                #self.iconify()
                self.root.scroll_listbox.wm_withdraw()
                #self.root.scroll_listbox.iconify()
                self.root.entry.delete("0", "end")
                self.root.entry.configure(fg="grey")
                self.root.entry.insert("0", self.root.text) #self.root.text #'Zadej název nebo čárový kód produktu'
                self.root.focus_set()

            else:
                self.root.entry.insert(tk.END, key)

                'třída scroll_listbox není hotová'
                #self.root.scroll_listbox.update()
                self.root.scroll_listbox.checkk()

        #event = tk.Event() #Zbytecny asi
        #event.widget = self.root.entry #Zbytecny asi
        #self.scroll_listbox.check(event)

        # Definování velikosti písma pro klávesy
        font_size = "20"

        # Vytvoření rámce pro klávesy
        frame = tk.Frame(self)
        frame.pack(expand=True, fill='both')

        # Layout kláves s přidanou numerickou řadou
        keys = [
            ['1', '2', '3', '4', '5', '6', '7', '8', '9', '0'],
            ['Q', 'W', 'E', 'R', 'T', 'Y', 'U', 'I', 'O', 'P'],
            ['A', 'S', 'D', 'F', 'G', 'H', 'J', 'K', 'L'],
            ['Z', 'X', 'C', 'V', 'B', 'N', 'M', 'DEL', 'ENTER', 'CLOSE'],
            ['Space']
        ]

        # Vytvoření kláves
        for row in keys:
            row_frame = tk.Frame(frame)
            row_frame.pack(side='top', expand=True, fill='both')
            for key in row:
                if key == "Space":
                    button = tk.Button(row_frame, text=key, command=lambda k=key: press(k), height=1, font=("Helvetica", font_size))
                    button.pack(side='left', expand=True, fill='both', padx=3, pady=3)
                else:
                    button = tk.Button(row_frame, text=key, command=lambda k=key: press(k), height=1, font=("Helvetica", font_size))
                    button.pack(side='left', expand=True, fill='both', padx=3, pady=3)

class Delete_inventory(tk.Toplevel):
    def __init__(self, parent:GUI):
        super().__init__(parent)
        # build ui
        #toplevel1 = tk.Tk() if master is None else tk.Toplevel(master)
        self.configure(background="#b2b2b2", height=464, width=966) #200x200
        self.minsize(483,232) #966/2,464/2
        #self.geometry(f"+{965/2}+{464/2}")
        self.resizable(width=False, height=False)
        self.overrideredirect("true")
        button3 = tk.Button(self)
        button3.configure(font="{ariel} 48 {}", overrelief="flat", text='Ne', command=self.Yes)
        button3.grid(column=0, ipadx=20, row=1)
        button4 = tk.Button(self)
        button4.configure(font="{ariel} 48 {}", text='Ano', command=self.No)
        button4.grid(column=1, row=1)
        label1 = tk.Label(self)
        label1.configure(
            background="#b2b2b2",
            font="{Arial} 24 {bold}",
            text='Chcete vymazat poslední inventuru?')
        label1.grid(column=0, columnspan=2, row=0)
        self.rowconfigure("all", weight=1)
        self.columnconfigure("all", weight=1)

        # Main widget
        #self.mainwindow = toplevel1
    def Yes(self) -> None:
        exit()
        pass #vymazani posledni inventury
    def No(self) -> None:
        exit()
        pass #Nic

class Settings(tk.Toplevel): #tk.Frame u settingu nemuze fungovat, protože ho otvírám ze dvou různých míst a frame nemůže mít 2 různe mastery(hlavní okno: root a TopLevel starovacího okna)
    def __init__(self, root: GUI): #Parenta mohu definovat jako třídu ve které je root - výhodou je, že vidím obsah této třídy
        super().__init__(root) #root.start_window == parent.start_window
        self.configure(background="#b2b2b2", height=464, width=966) #200x200
        #self.minsize(483,232) #966/2,464/2
        ##self.geometry(f"+{965/2}+{464/2}")
        self.geometry("1024x600")
        self.resizable(width=False, height=False)
        self.overrideredirect("true")
        ##self.rowconfigure("all", weight=1)
        #self.columnconfigure(0, weight=1)
        #self.rowconfigure(0, weight=1)
        #button_quiet = tk.Button(self)
        #button_quiet.configure(font="{ariel} 48 {}", overrelief="flat", text='Vypnout', command=quit, bg="red")
        #button_quiet.grid(column=0, row=0)

        #toplevel1 = tk.Tk() if master is None else tk.Toplevel(master)
        #self.configure(height=1024, width=600)
        #self.place(x=0, y=0)
        #self.configure(height=600, width=1024) #"1024x600"
        #self.grid_propagate(False)
        #self.start_window.overrideredirect(True) #Parametr pro TopLevel ne Frame
        #combobox1 = ttk.Combobox(self)
        #self.hmmm = tk.StringVar()
        #combobox1.configure(textvariable=self.hmmm, values='heey', width=6)
        #combobox1.grid(column=1, row=0)
        #combobox1.configure(validatecommand=self.heeys)
        button2 = tk.Button(self)
        button2.configure(
            width=8,
            background="red",
            font="{arial} 40 {}",
            justify="left",
            takefocus=False,
            command=quit,
            text='Vypnout')
        button2.grid(column=0, row=4)
        
        button3 = tk.Button(self)
        button3.configure(
            width=8,
            background="gray",
            font="{arial} 40 {}",
            justify="left",
            takefocus=False,
            text='Databáze')
        button3.grid(column=0, row=1)

        button4 = tk.Button(self)
        button4.configure(
            width=8,
            background="gray",
            font="{arial} 40 {}",
            justify="left",
            takefocus=False,
            text='Inventury')
        button4.grid(column=0, row=2)

        button5 = tk.Button(self)
        button5.configure(
            background="gray",
            font="{arial} 40 {}",
            justify="left",
            takefocus=False,
            command=self.back,
            text='Zpět')
        button5.place(x=850, y=490)

        button5 = tk.Button(self)
        button5.configure(
            width=8,
            background="gray",
            font="{arial} 40 {}",
            justify="left",
            takefocus=False,
            command=self.back,
            text='Uživatel')
        button5.grid(column=0, row=0)
        #combobox2 = ttk.Combobox(self)
        #combobox2.configure(width=6)
        #combobox2.grid(column=1, row=1)
        #combobox3 = ttk.Combobox(self)
        #combobox3.configure(width=6)
        #combobox3.grid(column=1, row=2)
        #label1 = tk.Label(self)
        #label1.configure(text='Jedotka zbytkového objemu:')
        #label1.grid(column=0, row=0)
        #label2 = tk.Label(self)
        #label2.configure(text='Jednotka max. objemu:')
        #label2.grid(column=0, row=1)
        #label3 = tk.Label(self)
        #label3.configure(text='Jednotka hmotnosti:')
        #label3.grid(column=0, row=2)
        self.rowconfigure("all", weight=1)
        self.columnconfigure("all", weight=1)

    def back(self):
        #self.place_forget()
        self.withdraw()

class Scroll_listbox(tk.Toplevel):
    def __init__(self, root: GUI):
        super().__init__(root)
        print("Vytvoření třídy Scroll_listbox")
        #self.parent = parent
        self.root = root
        self.geometry("940x200+10+60")
        self.title("SL")
        self.overrideredirect("true")
        self.rowconfigure(0, weight=1)
        self.columnconfigure(0, weight=1)

        self.listbox = tk.Listbox(self, font=("Helvetica",20)) #self, width=80, height=20, font=("Helvetica",20)
        self.listbox.grid(sticky="new")

        ##DEBUG---------------------- V plné verzi vymazat
        #self.listbox.bind("<<ListboxSelect>>", self.choose_2)

    def checkk(self):
        typed = self.root.entry.get()
        data = get_rows_by_name(typed)

        self.listbox.delete(0, tk.END)
        for item in data:
            #print("\033[31m[GUI, Scroll lis., checkk()]\033[0m", item)
            print("[blue][GUI, Scroll lis., checkk()][/blue]", item)
            self.listbox.insert(tk.END, item[0] + "       " + str(item[1]) + " l")


    def choose(self) -> str:

        if not self.listbox.curselection():
            return ""

        index = self.listbox.curselection()
        # Po tom co vybereme prvek a minimalnizujeme okno listboxu, tak stále prvek je označen(okno je minimalizovaný, ale vybraný prvek je stále zašedlý), proto musíme označení zrušit jinak v příštím stavu hledání nám táto metoda vyhodí posledně hledaný alkohol
        self.listbox.selection_clear(0, tk.END)
        print(self.listbox.get(index))

        self.root.scroll_listbox.withdraw()
        self.root.keyboard.withdraw()

        self.root.entry.delete("0", "end")
        self.root.entry.configure(fg="grey")
        self.root.entry.insert("0", self.root.text) #self.root.text # 'Zadej název nebo čárový kód produktu'
        # Bez tohoto zůstane focus stále na Entry, které bude ohraničené a bude v něm problikávat kurzor
        self.root.focus_set()
        
        name:str = self.listbox.get(index)
        #name = name.split()[0]

        match = re.match(r"^(.*?)(\s+\d+(\.\d+)?\s+l)$", name)
        if match:
            name = match.group(1).strip()
        else:
            name = name.strip()

        print("[GUI, Scroll lis., choose()]", "jMENO:", name)
        
        return name
        #return self.listbox.get(index)

    ##NEPOUŽÍVÁ SE----------------------------------

    def update(self, data):
        self.listbox.delete(0, tk.END)

        for item in data:
            self.listbox.insert(tk.END, item)

    def check(self, e):
        #typed = self.parent.entry.get()
        #typed = e.widget.get()
        typed = self.root.entry.get()
        if typed == '':
            data = self.destilaty

        else:
            data = []
            for item in self.destilaty:
                if typed.lower() in item.lower():
                    data.append(item)

        self.update(data)

    ##DEBUG----------------------------------

    def choose_2(self, event=None):
        index = self.listbox.curselection()
        name = self.listbox.get(index)
        print(name)

        #print(self.listbox.curselection())
        #print(self.listbox.p)


if __name__ == "__main__":
    app = GUI()
    #app.run()
    #tk.Toplevel()
    app.mainloop()