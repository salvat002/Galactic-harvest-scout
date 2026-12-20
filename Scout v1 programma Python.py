#!/usr/bin/env python3
"""
Galactic Harvest Scout v1 — i dati diventano tuoi
--------------------------------------------------
Risposta all'obiezione di Salvo (19 dicembre 2026): Scout v0 dipendeva
totalmente da una terza parte (NASA/JPL). Se il servizio cambia o cade,
Scout si rompe; e i dati di oggi invecchiano.

Cosa cambia in v1:
  Ogni scarico viene SALVATO in un database SQLite tuo, con data e fonte.
  Da quel momento Scout puo' lavorare OFFLINE sull'ultima copia salvata,
  e nel tempo costruisci uno storico: come cambiano delta-v e stime di
  ogni asteroide rilevazione dopo rilevazione. Lo storico e' tuo.

E' lo stesso principio della tua app entrate/uscite: Python + database.
Li' salvavi movimenti di denaro; qui salvi movimenti di asteroidi.

Uso:
  python3 galactic-harvest-scout-v1.py            # scarica NASA, salva, classifica
  python3 galactic-harvest-scout-v1.py --offline  # niente internet: usa il tuo database
  python3 galactic-harvest-scout-v1.py --demo     # prova offline, salva 3 esempi reali
  python3 galactic-harvest-scout-v1.py --storico  # mostra le rilevazioni salvate
  python3 galactic-harvest-scout-v1.py --top 20   # mostra i primi 20

Roadmap (idea di Salvo): v1 database tuo -> v2 piu' fonti e calcoli
orbitali propri -> un domani gli occhi della Demetra stessa.
"""

import argparse
import json
import sqlite3
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

API_URL = (
    "https://ssd-api.jpl.nasa.gov/nhats.api"
    "?dv=6&dur=360&stay=8&launch=2020-2045&h=26&occ=7"
)
FONTE = "NASA/JPL NHATS API v1.3"
DB_PREDEFINITO = Path(__file__).with_name("galactic-harvest-scout.db")

# Tre record reali NHATS (19 dicembre 2026), solo per la prova offline.
DEMO = [
    {"des": "2009 HC", "h": "24.6", "min_size": "20", "max_size": "91",
     "min_dv": {"dv": "4.583", "dur": 354}},
    {"des": "2000 SG344", "h": "24.7", "min_size": "20", "max_size": "89",
     "min_dv": {"dv": "3.563", "dur": 346}},
    {"des": "2023 YO1", "h": "25.9", "min_size": "11", "max_size": "51",
     "min_dv": {"dv": "4.120", "dur": 354}},
]


def apri_db(percorso):
    """Crea le tabelle se non esistono. Come nella tua app: prima lo schema."""
    db = sqlite3.connect(percorso)
    db.executescript(
        """
        CREATE TABLE IF NOT EXISTS rilevazioni (
            id INTEGER PRIMARY KEY,
            data_utc TEXT NOT NULL,
            fonte TEXT NOT NULL,
            n_asteroidi INTEGER NOT NULL
        );
        CREATE TABLE IF NOT EXISTS asteroidi (
            designazione TEXT PRIMARY KEY,
            h REAL,
            diametro_min_m REAL,
            diametro_max_m REAL,
            prima_vista TEXT NOT NULL,
            ultima_vista TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS misure (
            rilevazione_id INTEGER NOT NULL REFERENCES rilevazioni(id),
            designazione TEXT NOT NULL,
            delta_v_km_s REAL NOT NULL,
            durata_giorni INTEGER,
            PRIMARY KEY (rilevazione_id, designazione)
        );
        """
    )
    return db


def scarica():
    req = urllib.request.Request(API_URL, headers={"User-Agent": "GalacticHarvestScout/0.2"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        payload = json.load(resp)
    version = payload.get("signature", {}).get("version")
    if version != "1.3":
        print(f"Attenzione: versione API {version}, formato da riverificare.",
              file=sys.stderr)
    return payload.get("data", [])


def salva(db, dati, fonte):
    """Salva una rilevazione completa. Niente viene buttato: e' lo storico."""
    adesso = datetime.now(timezone.utc).isoformat(timespec="seconds")
    cur = db.execute(
        "INSERT INTO rilevazioni (data_utc, fonte, n_asteroidi) VALUES (?, ?, ?)",
        (adesso, fonte, len(dati)),
    )
    rilevazione_id = cur.lastrowid
    for a in dati:
        db.execute(
            """
            INSERT INTO asteroidi
                (designazione, h, diametro_min_m, diametro_max_m, prima_vista, ultima_vista)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(designazione) DO UPDATE SET
                h = excluded.h,
                diametro_min_m = excluded.diametro_min_m,
                diametro_max_m = excluded.diametro_max_m,
                ultima_vista = excluded.ultima_vista
            """,
            (a["des"], _float(a.get("h")), _float(a.get("min_size")),
             _float(a.get("max_size")), adesso, adesso),
        )
        db.execute(
            "INSERT OR REPLACE INTO misure VALUES (?, ?, ?, ?)",
            (rilevazione_id, a["des"], float(a["min_dv"]["dv"]), a["min_dv"].get("dur")),
        )
    db.commit()
    return rilevazione_id, adesso


def leggi_ultima(db):
    """Legge l'ultima rilevazione dal TUO database, senza internet."""
    riga = db.execute(
        "SELECT id, data_utc, fonte FROM rilevazioni ORDER BY id DESC LIMIT 1"
    ).fetchone()
    if riga is None:
        return None, []
    rilevazione_id, data_utc, fonte = riga
    righe = db.execute(
        """
        SELECT m.designazione, m.delta_v_km_s, m.durata_giorni,
               a.diametro_min_m, a.diametro_max_m, a.h
        FROM misure m JOIN asteroidi a ON a.designazione = m.designazione
        WHERE m.rilevazione_id = ?
        ORDER BY m.delta_v_km_s ASC
        """,
        (rilevazione_id,),
    ).fetchall()
    return (data_utc, fonte), righe


def stampa(righe, top):
    print(f"{'#':>3}  {'Asteroide':<14} {'delta-v':>8}  {'Durata':>7}  "
          f"{'Diametro stimato':>17}  H")
    print("-" * 68)
    for i, (des, dv, dur, dmin, dmax, h) in enumerate(righe[:top], 1):
        diam = f"{_fmt(dmin)}-{_fmt(dmax)} m"
        print(f"{i:>3}  {des:<14} {dv:>6.3f} km/s  {dur or '?':>4} gg  "
              f"{diam:>17}  {_fmt(h)}")


def stampa_storico(db):
    righe = db.execute(
        "SELECT id, data_utc, fonte, n_asteroidi FROM rilevazioni ORDER BY id"
    ).fetchall()
    if not righe:
        print("Nessuna rilevazione salvata ancora.")
        return
    for id_, data, fonte, n in righe:
        print(f"#{id_}  {data}  {fonte}  ({n} asteroidi)")


def _float(valore):
    try:
        return float(valore)
    except (TypeError, ValueError):
        return None


def _fmt(valore):
    if valore is None:
        return "?"
    return f"{valore:g}"


def main():
    parser = argparse.ArgumentParser(description="Galactic Harvest Scout v1")
    parser.add_argument("--demo", action="store_true",
                        help="prova offline con 3 esempi reali; li salva nel database")
    parser.add_argument("--offline", action="store_true",
                        help="non scaricare nulla: classifica dal tuo database")
    parser.add_argument("--storico", action="store_true",
                        help="mostra le rilevazioni salvate nel database")
    parser.add_argument("--top", type=int, default=10,
                        help="quanti asteroidi mostrare (default 10)")
    parser.add_argument("--db", default=str(DB_PREDEFINITO),
                        help="percorso del database SQLite")
    args = parser.parse_args()

    db = apri_db(args.db)

    if args.storico:
        stampa_storico(db)
        return

    if args.offline:
        print("Modalita' offline: leggo dal tuo database, niente NASA.\n")
    elif args.demo:
        salva(db, DEMO, "demo offline (3 esempi reali NHATS)")
        print("Modalita' demo: 3 esempi reali salvati nel tuo database.\n")
    else:
        print("Scarico i dati NASA/JPL NHATS...")
        dati = scarica()
        _, adesso = salva(db, dati, FONTE)
        print(f"Salvati {len(dati)} asteroidi nel tuo database ({adesso}).\n")

    meta, righe = leggi_ultima(db)
    if meta is None:
        print("Database vuoto: lancia Scout una volta con internet o con --demo.")
        return
    data_utc, fonte = meta
    print(f"Classifica dall'ultima rilevazione: {data_utc} — {fonte}")
    print(f"Asteroidi in classifica: {len(righe)}\n")
    stampa(righe, args.top)
    print("\nRicorda: delta-v basso = facile da raggiungere, "
          "non ancora 'ricco da scavare'.")
    print("Prossimo passo: incrociare una seconda fonte (composizione), "
          "poi calcoli orbitali propri.")


if __name__ == "__main__":
    main()
