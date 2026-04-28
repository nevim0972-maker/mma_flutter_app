import sqlite3
import os
import django

# Nastavení Django prostředí
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'main_project.settings')
django.setup()

from api.models import Destilat

def migrate_destilaty():
    # Cesta k tvojí původní databázi (uprav podle skutečnosti)
    old_db_path = '/home/adam/Desktop/bakalarka/destilaty.db'
    
    if not os.path.exists(old_db_path):
        print(f"Soubor {old_db_path} nebyl nalezen!")
        return

    conn = sqlite3.connect(old_db_path)
    cursor = conn.cursor()

    # Načtení dat ze staré tabulky
    cursor.execute("SELECT name, ean, max_volume, weight_empty, weight_full, image FROM destilaty")
    rows = cursor.fetchall()

    for row in rows:
        # Vytvoření záznamu v Djangu
        obj, created = Destilat.objects.get_or_create(
            name=row[0],
            defaults={
                'ean': row[1],
                'max_volume': row[2],
                'weight_empty': row[3],
                'weight_full': row[4],
                'image': row[5]
            }
        )
        if created:
            print(f"Importováno: {row[0]}")
        else:
            print(f"Přeskočeno (již existuje): {row[0]}")

    conn.close()
    print("Migrace dokončena!")

if __name__ == "__main__":
    migrate_destilaty()