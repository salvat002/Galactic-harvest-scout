"""
Galactic Harvest - Scout v2

Trova gli asteroidi vicini alla Terra raggiungibili con i dati
NASA/JPL, controlla se la NASA conosce la loro composizione e
salva i risultati in un database SQLite. Se la ricerca si
interrompe, alla ripartenza salta quelli già salvati.

Salvatore Trubia, 2026. Tutti i diritti riservati.
"""

import json
import sqlite3
import time
import urllib.request
from datetime import date

NHATS_URL = (
    "https://ssd-api.jpl.nasa.gov/nhats.api"
    "?dv=12&dur=450&stay=8&launch=2020-2045"
)
SBDB_URL = "https://ssd-api.jpl.nasa.gov/sbdb.api?sstr={}&phys-par=true"


def scarica_json(url):
    for tentativo in range(5):
        try:
            richiesta = urllib.request.Request(
                url, headers={"User-Agent": "GalacticHarvestScout"}
            )
            with urllib.request.urlopen(richiesta, timeout=60) as risposta:
                return json.load(risposta)
        except Exception:
            attesa = 5 * (tentativo + 1)
            time.sleep(attesa)
    raise RuntimeError("La NASA non risponde dopo 5 tentativi")


conn = sqlite3.connect("galactic_harvest.db")
cur = conn.cursor()
cur.execute(
    "CREATE TABLE IF NOT EXISTS asteroidi "
    "(nome TEXT PRIMARY KEY, delta_v REAL, h REAL, tipo TEXT, data TEXT)"
)
conn.commit()

gia_salvati = set(riga[0] for riga in cur.execute("SELECT nome FROM asteroidi"))
print(f"Già salvati nel database: {len(gia_salvati)}")

asteroidi = scarica_json(NHATS_URL)["data"]
print(f"Asteroidi da controllare: {len(asteroidi)}")

controllati = 0
errori = 0
for asteroide in asteroidi:
    nome = asteroide["des"]
    controllati += 1
    if nome in gia_salvati:
        continue
    delta_v = asteroide["min_dv"]["dv"]
    h = None
    tipo = "sconosciuto"
    try:
        risposta = scarica_json(SBDB_URL.format(nome.replace(" ", "%20")))
        for voce in risposta.get("phys_par", []):
            if voce["name"] == "H":
                h = float(voce["value"])
            if voce["name"] == "spec_T":
                tipo = voce["value"]
    except Exception:
        errori += 1
    cur.execute(
        "INSERT OR IGNORE INTO asteroidi VALUES (?, ?, ?, ?, ?)",
        (nome, delta_v, h, tipo, str(date.today())),
    )
    conn.commit()
    if controllati % 100 == 0:
        print(f"Controllati: {controllati} / {len(asteroidi)} | Errori: {errori}")
    time.sleep(0.5)

totale = cur.execute("SELECT COUNT(*) FROM asteroidi").fetchone()[0]
conosciuti = cur.execute(
    "SELECT COUNT(*) FROM asteroidi WHERE tipo != 'sconosciuto'"
).fetchone()[0]
print(f"Ricerca finita. Asteroidi salvati: {totale}")
print(f"Conosciuti: {conosciuti} | Sconosciuti: {totale - conosciuti}")

domande = {
    "1": (
        "I più facili da raggiungere",
        "SELECT nome, delta_v, h, tipo FROM asteroidi ORDER BY delta_v LIMIT 10",
    ),
    "2": (
        "I più grandi",
        "SELECT nome, delta_v, h, tipo FROM asteroidi "
        "WHERE h IS NOT NULL ORDER BY h LIMIT 10",
    ),
    "3": (
        "Facili e grandi insieme",
        "SELECT nome, delta_v, h, tipo FROM asteroidi "
        "WHERE h IS NOT NULL ORDER BY delta_v + h LIMIT 10",
    ),
    "4": (
        "Quelli di tipo conosciuto",
        "SELECT nome, delta_v, h, tipo FROM asteroidi WHERE tipo != 'sconosciuto'",
    ),
}

while True:
    print("\nCosa vuoi sapere?")
    for numero, (titolo, query) in domande.items():
        print(f"{numero} - {titolo}")
    print("0 - Esci")
    scelta = input("Scelta: ")
    if scelta == "0":
        break
    if scelta not in domande:
        print("Scelta non valida")
        continue
    titolo, query = domande[scelta]
    print(titolo)
    righe = cur.execute(query).fetchall()
    if len(righe) == 0:
        print("Nessun asteroide trovato: la NASA non conosce il tipo di nessuno.")
    for nome, delta_v, h, tipo in righe:
        print(f"Nome: {nome} | Delta-v km/s: {delta_v} | H: {h} | Tipo: {tipo}")

conn.close()
print("Fatto.")
