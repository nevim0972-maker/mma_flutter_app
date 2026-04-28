#↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓
#from GUI3 import GUI_MainWindows
#from GUI3 import Root
from gui import GUI
from GUI4_EEEE import MainWindow
from scale import Scale
from barcode_sensor import BarcodeSensor
from database3 import get_info_by_ean, write_data, check_duplicates, create_new_inventory_table, rename_last_table, delete_last_table
from database3 import *
from PIL import Image
import time

from decimal import Decimal
from enum import Enum

class Automat(Enum):
    STARTING_INVENTORY = 0
    CHECK_PORT = 1
    FINDING_DISTILLATE = 3
    SAME_DISDILLATE = 4
    WEIGHING = 5
    REMOVE_BOTTLE = 6
    ENDING_INVENTORY = 7

scale: Scale = Scale()
sensor: BarcodeSensor = BarcodeSensor()
app: GUI = GUI()

#distillate: Destilaty = None
distillate: Destilat = None

state_pre: Automat = Automat.STARTING_INVENTORY
set_up: bool = True

def state_machine(state: Automat) -> None:
    global state_pre
    global set_up

    match state:
        case Automat.STARTING_INVENTORY:
            state = starting_inventory()
        case Automat.CHECK_PORT:
            state = check_port()
        case Automat.FINDING_DISTILLATE:
            state = finding_distillate()
        case Automat.SAME_DISDILLATE:
            state = same_distillate()
        case Automat.WEIGHING:
            if app.unit_state == "ml":
                state = weighing()
            elif app.unit_state == "ks":
                state = quantity()
        case Automat.REMOVE_BOTTLE:
            state = remove_bottle()
    if state == Automat.ENDING_INVENTORY:
        state = stop_inventory(state_pre)

    if state_pre == state:
        set_up = False
    else:
        set_up = True
    state_pre = state

    app.after(10, state_machine, state)

def starting_inventory() -> Automat:

    if app.start_window != None:
        if app.start_window.winfo_viewable() == False:
            app.start_window.deiconify
    else:
        print("vytvoření okna")
        app.start_inventory()
    
    if app.button_start_pressed:
        app.button_start_pressed = False
        app.start_window.withdraw()
        return Automat.CHECK_PORT
    return Automat.STARTING_INVENTORY

def check_port() -> Automat:
    if app.button_stop_pressed:
        return Automat.ENDING_INVENTORY

    if not scale.open_port():
        app.label_proces.config(fg="red", text="Chyba: Port váhy se nepovedl otevřít.")
        #return Automat.CHECK_PORT
    
    if not sensor.open_port():
        app.label_proces.config(fg="red", text="Chyba: Port čtečky se nepovedl otevřít.")
        #return Automat.CHECK_PORT
    
    if scale.check_conection() == -2:
        app.label_proces.config(fg="red", text="Chyba: Port není otevřený")
        #return Automat.CHECK_PORT
    elif scale.check_conection() == -1:
        app.label_proces.config(fg="red", text="Chyba: Váha neodpovídá")
        #return Automat.CHECK_PORT

    create_new_inventory_table()
    return Automat.FINDING_DISTILLATE

def finding_distillate() -> Automat:
    global distillate
    if set_up:
        app.label_proces.config(fg="black", text="Proces: Naskenuj EAN kód")
        app.label_weight_unit.config(text="0,0 g")
        app.label_residual_volume_unit.config(bg="#d9d9d9", text="0,0 ml")
        app.label_name.config(text="Název:")
        app.label_max_volume_unit.config(text="0,0 l")
        app.button_stop.config(text="Ukončení\ninventury")
        if(app.canvas_id != None): 
            app.canvas_distillate.delete(app.canvas_id)
        app.entry.config(state="normal")
        app.button_table.config(state="normal")
        app.canvas2.configure(bg="white")

        app.canvas_distillate.itemconfigure(app.canvas_id, state="hidden")
        app.frame_canvas.grid()

        #sensor.turn_on_sensor()
    if app.button_stop_pressed:
        return Automat.ENDING_INVENTORY

    app.frame_canvas.grid()
    #ean:str = sensor.read_sensor_data()
    name: str = '' 
    if app.scroll_listbox != None: 
        name = app.scroll_listbox.choose()
    
    if name != '':
        distillate = get_info_by_name(name)
    #elif ean != '':
    #    distillate = get_info_by_ean(ean)
    else:
        return Automat.FINDING_DISTILLATE
    
    #if check_duplicates(distillate.name):
    #    return Automat.SAME_DISDILLATE

    return Automat.WEIGHING

def same_distillate() -> Automat:
    global set_up
    app.same_destillate()

    if app.button_same_no:
        app.button_same_no = False
        app.same_dest.withdraw()       
        return Automat.FINDING_DISTILLATE

    if app.button_same_yes:
        app.button_same_yes = False
        app.same_dest.withdraw() 
        return Automat.WEIGHING

    return Automat.SAME_DISDILLATE


def weighing() -> Automat:
    if set_up:
        start = time.perf_counter()
        app.frame_canvas.grid_remove()
    
        app.label_name.config(text="Název: "+distillate.name)
        MaxVolume = round(distillate.max_volume, 1)
        app.label_max_volume_unit.config(text=str(MaxVolume) + " l")

        if distillate.image != None:
            original_image = Image.open(f"Images/Alcohol/{distillate.image}")
            app.update_image(original_image)

        app.label_proces.config(fg="black", text="Proces: Zvažte láhev")
        app.button_stop.config(text="Zrušit\nvýběr")

        app.entry.config(state="disabled")
        app.button_table.config(state="disabled")
        app.canvas2.configure(bg="lightgrey")

        #sensor.turn_off_sensor()
        end = time.perf_counter() - start
        print(f"moje_funkce trvala {end:.6f} s")

    if app.button_stop_pressed:
        app.button_stop_pressed = False
        return Automat.FINDING_DISTILLATE
    
    #weight_str = scale.print_scale()
    #weight_split: list[str] = weight_str.split() 
    #weight = float(weight_split[0]) 
    #
    #max_weight = distillate.weight_full
    #min_weight = distillate.weight_empty
    #max_volume = distillate.max_volume
    #
    #if weight > max_weight:
    #    app.label_residual_volume_unit.config(text="MAX")
    #    app.label_proces.config(text="Chyba: Zvážená hmotnost přesahuje hmotnost plné láhve")
    #else:
    #    app.label_weight_unit.config(text=str(weight) + " g")
    #    
    #    # VÝPOČET ZBYTKOVÉHO OBJEMU
    #    weight_decimal = Decimal(weight)
    #    ro = (max_weight * Decimal(1000) - min_weight * Decimal(1000))/ (max_volume * Decimal(1000))
    #    v = (weight_decimal * Decimal(1000) - min_weight * Decimal(1000)) / ro
    #    v_ml_int = int(v) #konverze l -> ml
    #    
    #    if weight > min_weight:
    #        app.label_residual_volume_unit.config(text = str(v_ml_int) +" ml")
    #        if weight_str.find('g') != -1 and weight_str.find("0.0") == -1: #Vaha je sabilizovaná
    #            app.label_residual_volume_unit.config(bg="lightgreen")
    #            #write_data(distillate.name, v_ml_int)
    #            app.update_treeview(distillate.name, v_ml_int, "ml", distillate.max_volume)
    #            app.label_proces.config(text="Proces: Odeberte lahev z váhy")
    #            return Automat.REMOVE_BOTTLE
    #    else:
    #        app.label_residual_volume_unit.config(text = "0,0 ml")
    return Automat.WEIGHING

def quantity() -> Automat:
    app.entry_state = False
    app.entry.config(state="disabled")
    app.button_table.config(state="disabled")

    if not app.button_stop_pressed and not app.button_ok:
        return Automat.WEIGHING
    
    if app.button_ok:
        write_data(distillate.name, int(app.entry_quantity.get())*distillate.max_volume)
        app.update_treeview(distillate.name, int(app.entry_quantity.get()), "ks", distillate.max_volume)
        app.entry_quantity.delete(0, "end")

    app.button_stop_pressed = False
    app.button_ok = False
    return Automat.FINDING_DISTILLATE

def remove_bottle() -> Automat:
    if scale.print_scale().split()[0] == "0.0":
        return Automat.FINDING_DISTILLATE
    return Automat.REMOVE_BOTTLE

def stop_inventory(state: Automat) -> Automat:
    app.end_inventory()
    #sensor.turn_off_sensor()

    if app.button_no:
        app.button_no = False
        app.button_stop_pressed = False
        app.label_end_window.configure(text="Kdo vykonal inventuru?", fg="black")
        app.combobox_end_window.set("Vyberte vaše jméno")
        app.end_window.withdraw()
        #sensor.turn_on_sensor()
        return state
    
    elif app.button_yes:
        if app.combobox_end_window.get() == "" or app.combobox_end_window.get() == "Vyberte vaše jméno":
            app.label_end_window.configure(text="Vyberte, který uživatel provedl inventuru", fg="red")
            app.button_yes = False
            return state
        
        app.button_yes = False
        app.end_window.withdraw()
        rename_last_table(app.combobox_end_window.get())
        app.combobox_end_window.set("Vyberte vaše jméno")        
        return Automat.STARTING_INVENTORY
    
    elif app.button_delete_yes:
        app.label_end_window.configure(text="Kdo vykonal inventuru?", fg="black")
        app.combobox_end_window.set("Vyberte vaše jméno")
        app.button_delete_yes = False
        app.button_stop_pressed = False
        app.delete_window.withdraw()
        app.end_window.withdraw()
        delete_last_table()
        return Automat.STARTING_INVENTORY
    
    elif app.button_delete_no:
        app.label_end_window.configure(text="Kdo vykonal inventuru?", fg="black")
        app.combobox_end_window.set("Vyberte vaše jméno")
        app.button_delete_no = False
        app.delete_window.withdraw()

    return state
    

if __name__ == '__main__':
    state: Automat = Automat.STARTING_INVENTORY  
    state_machine(state)
    app.mainloop()


    
