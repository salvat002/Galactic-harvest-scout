# Galactic Harvest — Scout

Sono Salvatore Trubia, perito informatico di Gela. Galactic Harvest è il mio progetto: un'azienda mineraria spaziale che un giorno scaverà gli asteroidi per estrarne risorse.

Scout è il primo pezzo. È un programma Python che usa i dati pubblici NASA/JPL per trovare gli asteroidi vicini alla Terra più facili da raggiungere, e li classifica in base a quanta energia serve per arrivarci.

## Cosa ho trovato finora

- 123 asteroidi raggiungibili con i vincoli attuali. Il più facile è 2000 SG344.
- Ho interrogato la NASA sulla composizione di tutti e 123: **0 conosciuti, 123 sconosciuti**. I bersagli più facili da raggiungere sono quelli di cui nessuno sa cosa contengono.
- I risultati sono salvati in un database SQLite mio, con la data di ogni rilevazione.

## Come è fatto

- Python, senza librerie esterne
- Dati NASA/JPL: NHATS per la raggiungibilità, SBDB per le proprietà fisiche
- Database SQLite per tenere i dati anche offline
- Scritto e provato dal telefono, su Google Colab

## Dove voglio arrivare

Scout sceglie i bersagli. Poi verrà Apollo, la sonda che andrà a guardarli da vicino, e Demetra, la nave che li scaverà. Un pezzo alla volta, partendo da zero.

© 2026 Salvatore Trubia. Tutti i diritti riservati.
