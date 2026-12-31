# File dei limiti di velocità (provincia di Ancona)

Contiene dati © OpenStreetMap contributors (https://www.openstreetmap.org/copyright).

Il database `limiti-an.bin` è distribuito sotto Open Database License (ODbL) 1.0:
https://opendatacommons.org/licenses/odbl/1-0/

- Dati estratti il 31/12/2026 (circa 01:53 UTC) tramite Overpass API.
- SHA-256: vedi `limiti-an.sha256` (`sha256sum -c limiti-an.sha256`).
- È identico al file `assets/limiti-an.bin` nell'APK 0.1.1094.
- Script usati: `genera.py` (crea il file) e `condizionali.py` (stampa solo statistiche).
  Uso: `python3 genera.py limiti-an.bin`. Una nuova esecuzione usa i dati OSM di quel momento.

## Formato

File gzip; dentro, numeri big endian:

- intestazione: i 4 byte `LIM1`;
- poi, per ogni strada (o pezzo di strada), fino alla fine del file:
  - limite nel verso dei punti (1 byte, km/h; 0 = ignoto);
  - limite nel verso opposto (1 byte, km/h; 0 = ignoto);
  - senso unico (1 byte: 0 no, 1 nel verso dei punti, 2 opposto);
  - numero di punti (2 byte, senza segno);
  - per ogni punto: latitudine e longitudine (2 interi a 4 byte con segno, gradi × 100000).

Sono incluse anche le strade senza limite. I limiti possono essere errati o mancanti: vale la segnaletica.
