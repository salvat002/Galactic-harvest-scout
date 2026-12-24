# Galactic Harvest — Scout

Sono Salvatore Trubia, perito informatico di Gela. Galactic Harvest è il mio progetto: un'azienda mineraria spaziale che un giorno scaverà gli asteroidi per estrarne risorse.

Scout è il primo pezzo. È un programma Python che usa i dati pubblici NASA/JPL per trovare gli asteroidi vicini alla Terra più facili da raggiungere, e li classifica in base a quanta energia serve per arrivarci.

## Cosa ho trovato finora

- 635 asteroidi raggiungibili con i vincoli attuali. Il più facile è 2000 SG344, delta-v 3.563 km/s. Il più grande è 2001 CQ36, magnitudine H 22.74.

- Ho interrogato la NASA sulla composizione di tutti e 635: **0 conosciuti, 635 sconosciuti**. I bersagli più facili da raggiungere sono quelli di cui nessuno sa cosa contengono.

- Il miglior compromesso tra facilità e grandezza è 2010 CW266.

- I risultati sono salvati in un database SQLite mio, con la data di ogni rilevazione.

## Come è fatto

- Python, senza librerie esterne

- Dati NASA/JPL: NHATS per la raggiungibilità, SBDB per le proprietà fisiche

- Un unico database SQLite con nome, delta-v in km/s, magnitudine H e tipo spettrale di ogni asteroide

- Ricerca nascosta con contatore in tempo reale, poi un menu per interrogare il database: i più facili, i più grandi, facili e grandi insieme, quelli di tipo conosciuto

- Scritto e provato dal telefono, su Google Colab

## Dove voglio arrivare

Scout sceglie i bersagli. Poi verrà Apollo, la sonda che andrà a guardarli da vicino, e Demetra, la nave che li scaverà. Un pezzo alla volta, partendo da zero.

© 2026 Salvatore Trubia. Tutti i diritti riservati.
