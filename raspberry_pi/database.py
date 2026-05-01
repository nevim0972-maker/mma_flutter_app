from sqlalchemy import Column, Integer, Numeric, String, create_engine, text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import logging

Base = declarative_base()
last_table:str = None
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class Destilaty(Base):
    __tablename__ = "destilaty"

    name         = Column(String, primary_key=True)
    ean          = Column(String(13), index=True, nullable=False)  # CHAR(13)
    max_volume   = Column(Numeric(10, 1))   # [l]
    weight_empty = Column(Numeric(10, 3))   # [g]
    weight_full  = Column(Numeric(10, 3))   # [g]
    image        = Column(String)

     
class Inventory(Base):
    __tablename__ = 'inventory'

    name = Column(String, primary_key=True)
    volume = Column(Integer)


# Create an engine that stores data in the local directory's
# sqlalchemy_example.db file.
engine = create_engine('sqlite:///destilaty.db')
engine_inventory = create_engine('sqlite:///inventory.db')

Base.metadata.create_all(engine_inventory, tables=[Inventory.__table__]) 

# create a configured "Session" class
Session = sessionmaker(bind=engine)
Session_inventory = sessionmaker(bind=engine_inventory)

# create a Session
session = Session()
session_inventory = Session_inventory()

def create_new_inventory_table() -> None:
    try:
        # Získání aktuálního data a času
        current_time = datetime.now()
        table_name = current_time.strftime("inventory_%Y_%m_%d_%H%M%S")

        # Dynamické vytvoření nové třídy tabulky
        attrs = {
            '__tablename__': table_name,
            #'id': Column(Integer, primary_key=True),
            'name': Column(String, primary_key=True),
            'volume': Column(Integer),
            '__table_args__': {'extend_existing': True}
        }
        
        # Dynamické vytvoření nové třídy pomocí type
        NewTable = type(table_name, (Base,), attrs)
        
        # Vytvoření tabulky v databázi
        Base.metadata.create_all(engine_inventory, tables=[NewTable.__table__])

        global last_table
        last_table = table_name
        logging.info(f"Tabulka '{table_name}' byla úspěšně vytvořena.")
    except Exception as e:
        logging.error(f"Nastala chyba při vytváření tabulky: {e}")

def get_database() -> list[str]:
    try:
        session = Session()
        names = session.query(Destilaty.name).all()
        session.close()
        return [name[0] for name in names]
    except Exception as e:
        logging.error(f"Chyba při získávání dat z databáze: {e}")
        return []
     
#Získaá veškeré informace ke konkrétnímu EAN kódu
def get_info_by_ean(ean: str) -> Destilaty:
    session = Session()
    results = session.query(Destilaty).filter(Destilaty.ean == ean).all()
    session.close() #uzavření session, aby nedoslo k poškození dat nahodou
    print(results[0])
    return results[0]

#Získaá veškeré informace ke konkrétnímu názvu alkoholu
def get_info_by_name(name: str) -> Destilaty:
    session = Session()
    results = session.query(Destilaty).filter(Destilaty.name == name).all()
    session.close() #uzavření session, aby nedoslo k poškození dat nahodou
    return results[0]

#Vyhledá všechny názvy alkoholu na základě zadaného stringu - vyhledávání pro listbox
#Při předání prázdného řetězce se vypíše celá databáze
def get_rows_by_name(substring: str) -> list[tuple[str, float]]: #Potřebuji
    try:
        results = session.query(Destilaty.name, Destilaty.max_volume).filter(Destilaty.name.like(f"{substring}%")).all()
        return results
    except Exception as e:
        print(f"Chyba při hledání dat: {e}")
        return []

#Hledá duplicitní destilát - již evidovaný 
def check_duplicates(aName: str) -> bool:

    if last_table is None:
        logging.error("Není nastavena žádná tabulka pro hledání.")
        return False

    try:
        # Připojení k databázi
        session = Session_inventory()

        # Dynamické získání tabulky podle názvu, bez potřeby reflektování metadat
        table = Base.metadata.tables.get(last_table)
        
        if table is None:
            logging.error(f"Tabulka '{last_table}' nebyla nalezena.")
            session.close()
            return False

        # Dotazování dat
        result = session.query(table).filter(table.c.name == aName).first()

        # Uzavření session
        session.close()

        # Vrácení výsledku
        return result is not None
    except Exception as e:
        logging.error(f"Chyba při hledání dat v tabulce '{last_table}': {e}")
        return False

def write_data(aName, aVolume) -> None:
    try:
        if last_table is None:
            logging.error("Nebyla vytvořena žádná tabulka pro zápis dat")
            return

        # Připojení k databázi
        session = Session_inventory()

        # Získání tabulky podle názvu
        table = Base.metadata.tables.get(last_table)
        
        if table is None:
            logging.error(f"Tabulka '{last_table}' nebyla nalezena.")
            session.close()
            return

        # Vložení dat do tabulky
        insert_stmt = table.insert().values(name=aName, volume=aVolume)
        session.execute(insert_stmt)
        session.commit()

        # Uzavření session
        session.close()

        logging.info(f"Data byla úspěšně zapsána do tabulky '{last_table}'")
    except Exception as e:
        logging.error(f"Chyba při zápisu dat do tabulky '{last_table}': {e}")
        if 'session' in locals():
            session.rollback()
            session.close()

def rename_last_table(new_suffix: str):
    global last_table
    try:
        new_name = f"{last_table}_{new_suffix}"
        with engine_inventory.connect() as connection:
            connection.execute(text(f"ALTER TABLE {last_table} RENAME TO {new_name}"))
            last_table = new_name
            logging.info(f"Tabulka '{last_table}' byla úspěšně přejmenována na '{new_name}'.")
    except Exception as e:
        logging.error(f"Nastala chyba při přejmenování tabulky: {e}")

def delete_last_table():
    global last_table
    try:
        with engine_inventory.connect() as connection:
            connection.execute(text(f"DROP TABLE {last_table}"))
            last_table = None
            logging.info(f"Tabulka byla úspěšně smazána.")
    except Exception as e:
        logging.error(f"Nastala chyba při mazání tabulky: {e}")

