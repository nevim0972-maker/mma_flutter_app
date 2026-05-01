from __future__ import annotations

import logging
import os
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

django.setup()

from api.models import Destilat, InventorySession, InventoryItem

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
last_session_id: int | None = None


def _get_current_session() -> InventorySession:
    if last_session_id is None:
        raise RuntimeError('Neexistuje aktivní inventura.')

    try:
        return InventorySession.objects.get(pk=last_session_id)
    except InventorySession.DoesNotExist:
        raise RuntimeError('Aktivní inventura již neexistuje.')


def create_new_inventory_table() -> None:
    try:
        session = InventorySession.objects.create(description='')
        global last_session_id
        last_session_id = session.pk
        logging.info(
            f"Inventura #{session.pk} vytvořena dne {session.created_at.strftime('%Y_%m_%d_%H%M%S')}"
        )
    except Exception as e:
        logging.error(f"Nastala chyba při vytváření inventury: {e}")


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


def get_current_inventory_items() -> list[tuple[str, float, str]]:
    try:
        if last_session_id is None:
            return []
        session = InventorySession.objects.get(pk=last_session_id)
        items = InventoryItem.objects.filter(session=session).select_related('destilat')
        result = []
        for item in items:
            name = item.destilat.name
            volume = float(item.volume)
            unit = 'ml'
            result.append((name, volume, unit))
        return result
    except Exception as e:
        logging.error(f"Chyba při načítání inventurních položek: {e}")
        return []


# Hledá duplicitní destilát - již evidovaný
def check_duplicates(aName: str) -> bool:
    try:
        session = _get_current_session()
        return InventoryItem.objects.filter(session=session, destilat__name=aName).exists()
    except Exception as e:
        logging.error(f"Chyba při hledání duplicitní položky: {e}")
        return False


def write_data(aName, aVolume) -> None:
    try:
        session = _get_current_session()
        destilat = Destilat.objects.get(name=aName)
        InventoryItem.objects.create(session=session, destilat=destilat, volume=aVolume)
    except Destilat.DoesNotExist:
        logging.error(f"Destilát s názvem '{aName}' nebyl nalezen.")
    except Exception as e:
        logging.error(f"Chyba při zápisu dat do inventury: {e}")


def rename_last_table(new_suffix: str):
    try:
        session = _get_current_session()
        session.description = new_suffix
        session.save()
        logging.info(f"Inventura #{session.pk} byla přiřazena zaměstnanci '{new_suffix}'.")
    except Exception as e:
        logging.error(f"Chyba při pojmenování inventury: {e}")


def delete_last_table():
    global last_session_id
    try:
        session = _get_current_session()
        session.delete()
        logging.info(f"Inventura #{session.pk} byla smazána.")
        last_session_id = None
    except Exception as e:
        logging.error(f"Chyba při mazání inventury: {e}")

