#!/usr/bin/env python3
"""Km con limite che genera.py scarta per le chiavi "conditional". Dati (c) OpenStreetMap, ODbL."""
import math
from collections import defaultdict
import genera

def km(g):
    return sum(6371.0 * math.hypot(
        math.radians(b["lon"] - a["lon"]) * math.cos(math.radians((a["lat"] + b["lat"]) / 2)),
        math.radians(b["lat"] - a["lat"])) for a, b in zip(g, g[1:]))

def stampa(dati):
    totale, persi, valori = defaultdict(float), defaultdict(float), defaultdict(float)
    for w in dati["elements"]:
        tag, lung = w.get("tags", {}), km(w.get("geometry", []))
        if not any(genera.numero(tag.get(k)) for k in ("maxspeed", "maxspeed:forward", "maxspeed:backward")):
            continue
        gruppi = ["TUTTE"]
        if tag.get("highway", "").startswith("motorway"):
            gruppi.append("autostrada")
        if "SS16" in tag.get("ref", "").replace(" ", "").split(";"):
            gruppi.append("SS16")
        cond = sorted(k for k in tag if k.startswith("maxspeed") and "conditional" in k)
        for g in gruppi:
            totale[g] += lung
            if cond:
                persi[g] += lung
                for k in cond:
                    valori[g, k, tag[k]] += lung
    for g in totale:
        print("COND %s: con limite %.1f km, persi %.1f km (%.1f%%)" % (g, totale[g], persi[g], 100 * persi[g] / totale[g]))
    for (g, k, v), n in sorted(valori.items(), key=lambda x: (x[0][0], -x[1])):
        if g != "TUTTE" and n >= 0.5:
            print("COND %s | %s = %s | %.1f km" % (g, k, v, n))
