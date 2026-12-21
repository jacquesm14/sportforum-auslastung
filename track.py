#!/usr/bin/env python3
"""Erfasst die aktuelle Auslastung der TV-Jahn-Rheine-Studios und hängt sie an data/auslastung.csv an."""
import csv, datetime, os, time, urllib.request
from zoneinfo import ZoneInfo
from oeffnungszeiten import offen

URL = "https://www.tvjahnrheine.de/_media/themes/1/layout/auslastung.php?timestamp={}"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "auslastung.csv")
TZ = ZoneInfo("Europe/Berlin")

def fetch():
    req = urllib.request.Request(URL.format(int(time.time() * 1000)),
                                 headers={"User-Agent": "Mozilla/5.0 (auslastung-tracker)",
                                          "Cache-Control": "no-cache"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read().decode("utf-8-sig", "replace").lstrip("\ufeff")

def main():
    text = fetch()
    now = datetime.datetime.now(TZ).strftime("%Y-%m-%d %H:%M:%S")
    rows, gelesen = [], 0
    for rec in csv.reader(text.strip().splitlines(), delimiter=";"):
        if len(rec) < 4:
            continue
        sid, name, count, stamp = (x.strip().lstrip("\ufeff").strip('"') for x in rec[:4])
        src = datetime.datetime.strptime(stamp.strip(), "%d.%m.%Y %H:%M:%S")
        gelesen += 1
        # Außerhalb der Öffnungszeiten nicht erfassen: dort zählt die Quelle nur Restwerte herunter
        if not offen(sid, src):
            print("geschlossen, nicht erfasst:", sid, name, count, src)
            continue
        rows.append([now, src.strftime("%Y-%m-%d %H:%M:%S"), sid, name, int(count)])
    if not gelesen:
        raise SystemExit("Keine Daten im Response: " + text[:200])
    if not rows:
        return
    new = not os.path.exists(OUT)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["abgerufen", "stand_quelle", "studio_id", "studio", "personen"])
        w.writerows(rows)
    for r in rows:
        print(r)

if __name__ == "__main__":
    main()
