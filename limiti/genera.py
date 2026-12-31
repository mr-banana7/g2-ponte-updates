#!/usr/bin/env python3
"""File dei limiti per il Ponte (provincia di Ancona). Dati (c) OpenStreetMap contributors, ODbL.

Contiene TUTTE le strade percorribili, anche senza limite: servono a riconoscere le parallele.
Formato (gzip, big endian): "LIM1", poi per ogni strada: limite avanti (u8), limite indietro (u8),
senso unico (u8), numero punti (u16), punti (lat, lon in int32 * 1e5). 0 = limite ignoto.
"""
import gzip, hashlib, json, struct, sys, time, urllib.parse, urllib.request

QUERY = """[out:json][timeout:300];
area["boundary"="administrative"]["admin_level"="6"]["ISO3166-2"="IT-AN"]->.p;
way["highway"~"^((motorway|trunk|primary|secondary|tertiary)(_link)?|unclassified|residential|living_street|service)$"](area.p);
out tags geom;"""

def numero(v):
    v = str(v or "").strip()
    return int(v) if v.isdigit() and 0 < int(v) <= 150 else 0

def strada(tag):
    # Limiti a orario o condizione: nel dubbio, ignoti.
    condizionato = any(k.startswith("maxspeed") and "conditional" in k for k in tag)
    def lato(k):
        return 0 if condizionato else numero(tag.get(k, tag.get("maxspeed")))
    unico = tag.get("oneway")
    if unico is None and (tag.get("highway") == "motorway" or tag.get("junction") == "roundabout"):
        unico = "yes"
    senso = 1 if unico in ("yes", "1", "true") else 2 if unico == "-1" else 0
    return lato("maxspeed:forward"), lato("maxspeed:backward"), senso

def scarica():
    corpo = urllib.parse.urlencode({"data": QUERY}).encode()
    req = urllib.request.Request("https://overpass-api.de/api/interpreter", corpo,
                                 {"User-Agent": "g2-ponte-limiti/1.0"})
    for tentativo in (1, 2, 3):
        try:
            with urllib.request.urlopen(req, timeout=330) as r:
                return json.load(r)
        except OSError:
            if tentativo == 3:
                raise
            time.sleep(60)

if __name__ == "__main__":
    dati = scarica()
    if dati.get("remark"):
        sys.exit("Risposta incompleta: " + dati["remark"])
    out, strade, punti = bytearray(b"LIM1"), 0, 0
    for w in dati["elements"]:
        g = w.get("geometry", [])
        for i in range(0, max(len(g) - 1, 0), 60000):
            pezzo = g[i:i + 60001]
            out += struct.pack(">BBBH", *strada(w.get("tags", {})), len(pezzo))
            for p in pezzo:
                out += struct.pack(">ii", round(p["lat"] * 1e5), round(p["lon"] * 1e5))
            strade += 1
            punti += len(pezzo)
    if strade < 5000:
        sys.exit("Troppo poche strade: %d" % strade)
    # mtime fisso: stessi dati, stesso file.
    compresso = gzip.compress(bytes(out), 9, mtime=0)
    open(sys.argv[1], "wb").write(compresso)
    print(strade, "strade,", punti, "punti,", len(compresso) // 1024, "KB")
    print("sha256", hashlib.sha256(compresso).hexdigest())
    import condizionali
    condizionali.stampa(dati)
