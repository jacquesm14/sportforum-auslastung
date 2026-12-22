#!/usr/bin/env python3
"""Schreibt data/widget.json: kleine Zusammenfassung für das iPhone-Widget (letzter Wert, heutiger Verlauf, üblicher Verlauf des Wochentags, Öffnungszeiten heute in Minuten)."""
import csv, datetime, json, os
from zoneinfo import ZoneInfo
from oeffnungszeiten import offen, zeiten

BASE = os.path.dirname(os.path.abspath(__file__))
CSV = os.path.join(BASE, "data", "auslastung.csv")
OUT = os.path.join(BASE, "data", "widget.json")
TZ = ZoneInfo("Europe/Berlin")
NAMEN = {"4": "Sportpark", "5": "Sportforum"}
SLOT = 15  # Minuten

def mitternacht(tag):
    return datetime.datetime.combine(tag, datetime.time(), TZ)

def main():
    seen, per = set(), {}
    with open(CSV, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            sid, stand = r["studio_id"].strip('"\ufeff'), r["stand_quelle"]
            if sid not in NAMEN or (sid, stand) in seen:
                continue
            seen.add((sid, stand))
            t = datetime.datetime.strptime(stand, "%Y-%m-%d %H:%M:%S").replace(tzinfo=TZ)
            if not offen(sid, t):   # Werte außerhalb der Öffnungszeiten (ältere Daten) ignorieren
                continue
            per.setdefault(sid, []).append((t, int(r["personen"])))
    now = datetime.datetime.now(TZ)
    heute = now.date()
    studios = {}
    for sid, werte in per.items():
        werte.sort()
        tage = {}
        for t, v in werte:
            tage.setdefault(t.date(), {}).setdefault((t.hour * 60 + t.minute) // SLOT, []).append(v)
        # üblicher Verlauf: gleicher Wochentag, ohne heute, ohne geschlossene Tage (nur Nullen)
        summe, anzahl, n_tage = [0.0] * 96, [0] * 96, 0
        for d, slots in tage.items():
            if d == heute or d.weekday() != heute.weekday() or max(max(v) for v in slots.values()) == 0:
                continue
            n_tage += 1
            for s, v in slots.items():
                summe[s] += sum(v) / len(v); anzahl[s] += 1
        ueblich = [round(summe[i] / anzahl[i], 1) if anzahl[i] else None for i in range(96)]
        t_last, v_last = werte[-1]
        studios[sid] = {
            "name": NAMEN[sid], "wert": v_last, "stand": int(t_last.timestamp() * 1000),
            "heute": [[s, round(sum(v) / len(v))] for s, v in sorted(tage.get(heute, {}).items())],
            "ueblich": ueblich, "tage": n_tage,
            "offenHeute": [[v, b] for v, b in zeiten(sid, heute)], "offenJetzt": offen(sid, now),
            # Öffnungsintervalle ab heute als Zeitstempel (ms): so weiß das Widget auch offline, wann es wieder öffnet
            "oeffnungen": [[int((mitternacht(heute + datetime.timedelta(days=i)) + datetime.timedelta(minutes=m)).timestamp() * 1000) for m in z]
                           for i in range(8) for z in zeiten(sid, heute + datetime.timedelta(days=i))],
            "max2tage": max((v for t, v in werte if t >= now - datetime.timedelta(days=2)), default=0),
        }
    haupt = "4" if studios.get("4", {}).get("max2tage", 0) >= 5 else "5"
    json.dump({"erstellt": int(now.timestamp() * 1000), "haupt": haupt, "slotMin": SLOT, "studios": studios},
              open(OUT, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))

if __name__ == "__main__":
    main()
