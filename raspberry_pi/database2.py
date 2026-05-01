from __future__ import annotations

import logging
import os
import re
import sys
from datetime import datetime
from pathlib import Path

# Přidání Django aplikace do cesty
BASE_DIR = Path(__file__).resolve().parent
DJANGO_BACKEND_DIR = BASE_DIR / 'django_backend'
if str(DJANGO_BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(DJANGO_BACKEND_DIR))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'main_project.settings')

import django
from django.db import connection

django.setup()

from api.models import Destilat

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
last_table: str | None = None


def _sanitize_table_name(name: str) -> str:
    return re.sub(r'[^0-9A-Za-z_]', '_', name)


def create_new_inventory_table() -> None:
    try:
        current_time = datetime.now()
        table_name = current_time.strftime('inventory_%Y_%m_%d_%H%M%S')
        table_name = _sanitize_table_name(table_name)

        with connection.cursor() as cursor:
            cursor.execute(
                f"CREATE TABLE IF NOT EXISTS {table_name} (name TEXT PRIMARY KEY, volume INTEGER)"
            )

        global last_table
        last_table = table_name
        logging.info(f"Tabulka '{table_name}' byla úspěšně vytvořena.")
    except Exception as e:
        logging.error(f"Nastala chyba při vytváření tabulky: {e}")


def get_database() -> list[str]:
    try:
        return list(Destilat.objects.values_list('name', flat=True))
    except Exception as e:
        logging.error(f"Chyba při získávání dat z databáze: {e}")
        return []


# Získá veškeré informace ke konkrétnímu EAN kódu
def get_info_by_ean(ean: str) -> Destilat:
    results = list(Destilat.objects.filter(ean=ean))
    return results[0]


# Získá veškeré informace ke konkrétnímu názvu alkoholu
def get_info_by_name(name: str) -> Destilat:
    results = list(Destilat.objects.filter(name=name))
    return results[0]


# Vyhledá všechny názvy alkoholu na základě zadaného stringu - vyhledávání pro listbox
# Při předání prázdného řetězce se vypíše celá databáze
def get_rows_by_name(substring: str) -> list[tuple[str, float]]:
    try:
        queryset = Destilat.objects.filter(name__startswith=substring)
        results = queryset.values_list('name', 'max_volume')
        return [(name, float(max_volume)) for name, max_volume in results]
    except Exception as e:
        logging.error(f"Chyba při hledání dat: {e}")
        return []


# Hledá duplicitní destilát - již evidovaný
def check_duplicates(aName: str) -> bool:
    if last_table is None:
        logging.error('Není nastavena žádná tabulka pro hledání.')
        return False

    sanitized = _sanitize_table_name(last_table)
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                f"SELECT 1 FROM {sanitized} WHERE name = ? LIMIT 1",
                [aName],
            )
            return cursor.fetchone() is not None
    except Exception as e:
        logging.error(f"Chyba při hledání dat v tabulce '{last_table}': {e}")
        return False


def write_data(aName, aVolume) -> None:
    if last_table is None:
        logging.error('Nebyla vytvořena žádná tabulka pro zápis dat')
        return

    sanitized = _sanitize_table_name(last_table)
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                f"INSERT INTO {sanitized} (name, volume) VALUES (?, ?)",
                [aName, aVolume],
            )
    except Exception as e:
        logging.error(f"Chyba při zápisu dat do tabulky '{last_table}': {e}")


def rename_last_table(new_suffix: str):
    global last_table
    if last_table is None:
        logging.error('Není nastavena žádná tabulka pro přejmenování.')
        return

    sanitized_suffix = _sanitize_table_name(new_suffix)
    new_name = f"{last_table}_{sanitized_suffix}"
    old_name = _sanitize_table_name(last_table)

    try:
        with connection.cursor() as cursor:
            cursor.execute(f"ALTER TABLE {old_name} RENAME TO {new_name}")
        last_table = new_name
        logging.info(f"Tabulka '{old_name}' byla úspěšně přejmenována na '{new_name}'.")
    except Exception as e:
        logging.error(f"Nastala chyba při přejmenování tabulky: {e}")


def delete_last_table():
    global last_table
    if last_table is None:
        logging.error('Není nastavena žádná tabulka pro smazání.')
        return

    sanitized = _sanitize_table_name(last_table)
    try:
        with connection.cursor() as cursor:
            cursor.execute(f"DROP TABLE IF EXISTS {sanitized}")
        logging.info(f"Tabulka '{sanitized}' byla úspěšně smazána.")
        last_table = None
    except Exception as e:
        logging.error(f"Nastala chyba při mazání tabulky: {e}")

