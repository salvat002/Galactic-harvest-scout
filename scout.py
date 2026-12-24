"""Galactic Harvest Scout v1.0

Scarica dalla NASA/JPL gli asteroidi vicini alla Terra piu' raggiungibili,
ne raccoglie delta-v, magnitudine H e tipo spettrale, li salva in un
database SQLite e permette di interrogarli dal menu.

Salvatore Trubia, 2026. Tutti i diritti riservati.
"""

import urllib.request, json, sqlite3, time
from datetime import date

print("GH Scout v1.0 - Ricerca in corso...")
url_nhats = "https://ssd-api.jpl.nasa.gov/nhats.api?dv=6&dur=360&stay=8&launch=2020-2045"
req = urllib.request.Request(url_nhats, headers={"User-Agent": "GalacticHarvestScout"})
with urllib.request.urlopen(req) as r:
    dati = json.load(r)["data"]

conn = sqlite3.connect("galactic_harvest.db")
try:
    cur = conn.cursor()
    cur.execute("CREATE TABLE IF NOT EXISTS asteroidi (nome TEXT, delta_v REAL, h REAL, tipo TEXT, data TEXT)")
    cur.execute("DELETE FROM asteroidi")
    controllati = 0
    conosciuti = 0
    for a in dati:
        nome = a["des"]
        delta_v = a["min_dv"]["dv"]
        url = "https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=" + nome.replace(" ", "%20") + "&phys-par=true"
        req = urllib.request.Request(url, headers={"User-Agent": "GalacticHarvestScout"})
        with urllib.request.urlopen(req) as r:
            risposta = json.load(r)
        h = None
        tipo = "sconosciuto"
        for voce in risposta.get("phys_par", []):
            if voce["name"] == "H":
                h = float(voce["value"])
            if voce["name"] == "spec_T":
                tipo = voce["value"]
        cur.execute("INSERT INTO asteroidi VALUES (?, ?, ?, ?, ?)", (nome, delta_v, h, tipo, str(date.today())))
        controllati = controllati + 1
        if tipo != "sconosciuto":
            conosciuti = conosciuti + 1
        print("Controllati:", controllati, "/", len(dati), "| Conosciuti:", conosciuti, "| Sconosciuti:", controllati - conosciuti, end="\r")
        time.sleep(0.5)
    conn.commit()
    print()
    print("Ricerca finita. Asteroidi salvati:", controllati)
    print("1 - I più facili da raggiungere")
    print("2 - I più grandi")
    print("3 - Facili e grandi insieme")
    print("4 - Quelli di tipo conosciuto")
    scelta = input("Scegli un numero: ")
    if scelta == "1":
        ordine = "delta_v"
    elif scelta == "2":
        ordine = "h"
    elif scelta == "3":
        ordine = "delta_v + h"
    else:
        ordine = "nome"
    if scelta == "4":
        cur.execute("SELECT nome, delta_v, h, tipo FROM asteroidi WHERE tipo != 'sconosciuto'")
    else:
        cur.execute("SELECT nome, delta_v, h, tipo FROM asteroidi ORDER BY " + ordine + " LIMIT 10")
    righe = cur.fetchall()
    if len(righe) == 0:
        print("Nessun asteroide trovato: la NASA non conosce il tipo di nessuno.")
    else:
        for nome, delta_v, h, tipo in righe:
            print("Nome:", nome, "| Delta-v km/s:", delta_v, "| H:", h, "| Tipo:", tipo)
finally:
    conn.close()
