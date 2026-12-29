# Galactic Harvest — Scout

Sono Salvatore Trubia, perito informatico di Gela. Galactic Harvest è il mio progetto: un'azienda mineraria spaziale che un giorno scaverà gli asteroidi per estrarne risorse.

Scout è il primo pezzo. Scout incrocia i dati NASA/JPL su traiettorie e tipo spettrale. Su 7.303 asteroidi raggiungibili tra il 2020 e il 2045, solo 1 ha una composizione conosciuta.

## Cosa ho trovato

- 7.303 asteroidi raggiungibili con finestre di lancio tra il 2020 e il 2045, delta-v massimo 12 km/s, missione massima 450 giorni e permanenza minima 8 giorni.

- Ho controllato la composizione di tutti: **1 conosciuto, 7.302 sconosciuti**. L'unico di tipo conosciuto è 1943, tipo S, magnitudine H 15,66 e delta-v 11,705 km/s: è il più grande della lista, ma anche tra i più difficili da raggiungere.

- Il miglior compromesso tra facilità e grandezza è 99942 Apophis, delta-v 7,368 km/s e magnitudine H 19,09. Il suo tipo è sconosciuto.

- I risultati sono salvati in un database SQLite, con nome, delta-v in km/s, magnitudine H, tipo spettrale e data di rilevazione di ogni asteroide.

## Da Scout ad Apollo

Scout è il precursore software di Apollo: seleziona da Terra gli asteroidi raggiungibili con composizione sconosciuta. Apollo, la futura sonda esploratrice, li raggiungerà, ne analizzerà la composizione sul posto e lascerà un beacon per la GH-1 Demetra.

Scout seleziona → Apollo analizza e lascia il beacon → Demetra scava

## Come è fatto

- Python, senza librerie esterne
- Dati NASA/JPL: NHATS per la raggiungibilità, SBDB per le proprietà fisiche e il tipo spettrale
- Un unico database SQLite, senza doppioni
- Se la ricerca si interrompe, alla ripartenza Scout salta gli asteroidi già salvati e continua da dove era rimasto
- Se la connessione con la NASA cade, riprova da solo
- Contatore durante la ricerca, poi un menu per interrogare il database: i più facili da raggiungere, i più grandi, facili e grandi insieme, quelli di tipo conosciuto
- Provato dal telefono, su Google Colab

## Dove voglio arrivare

Scout sceglie i bersagli. Poi verrà Apollo, la sonda che andrà a guardarli da vicino, e Demetra, la nave che li scaverà. Un pezzo alla volta, partendo da zero.

© 2026 Salvatore Trubia. Tutti i diritti riservati.
