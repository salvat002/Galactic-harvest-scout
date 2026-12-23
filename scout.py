"""
Galactic Harvest - Scout

Trova gli asteroidi vicini alla Terra piu facili da raggiungere
con i dati NASA/JPL, controlla se la NASA conosce la loro
composizione e salva i risultati in un database SQLite.

Salvatore Trubia, 2026. Tutti i diritti riservati.
"""

import json
import sqlite3
import urllib.request
from datetime import date

NHATS_URL = (
    "https://ssd-api.jpl.nasa.gov/nhats.api"
    "?dv=6&dur=360&stay=8&launch=2020-2045"
)
SBDB_URL = "https://ssd-api.jpl.nasa.gov/sbdb.api?sstr={}&phys-par=true"
HEADERS = {"User-Agent": "GalacticHarvestScout"}


def scarica_json(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def asteroidi_raggiungibili():
    dati = scarica_json(NHATS_URL)["data"]
    dati.sort(key=lambda a: a["min_dv"]["dv"])
    return dati


def tipo_spettrale(nome):
    url = SBDB_URL.format(nome.replace(" ", "%20"))
    risposta = scarica_json(url)
    for voce in risposta.get("phys_par", []):
        if voce["name"] == "spec_T":
            return voce["value"]
    return "sconosciuto"


def main():
    asteroidi = asteroidi_raggiungibili()
    print(f"Asteroidi raggiungibili: {len(asteroidi)}")

    conn = sqlite3.connect("scout.db")
    cur = conn.cursor()
    cur.execute(
        "CREATE TABLE IF NOT EXISTS composizione "
        "(nome TEXT, tipo TEXT, data TEXT)"
    )
    cur.execute("DELETE FROM composizione")

    conosciuti = 0
    sconosciuti = 0
    for a in asteroidi:
        nome = a["des"]
        tipo = tipo_spettrale(nome)
        print(nome, "-", tipo)
        cur.execute(
            "INSERT INTO composizione VALUES (?, ?, ?)",
            (nome, tipo, str(date.today())),
        )
        if tipo == "sconosciuto":
            sconosciuti = sconosciuti + 1
        else:
            conosciuti = conosciuti + 1

    conn.commit()
    conn.close()
    print("Conosciuti:", conosciuti)
    print("Sconosciuti:", sconosciuti)
    print("Salvati nel database")


if __name__ == "__main__":
    main()
