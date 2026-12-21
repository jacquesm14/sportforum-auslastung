"""Öffnungszeiten der Studios aus oeffnungszeiten.json (gleiche Regeln wie in index.html)."""
import datetime, json, os

_DATEI = os.path.join(os.path.dirname(os.path.abspath(__file__)), "oeffnungszeiten.json")
_OZ = json.load(open(_DATEI, encoding="utf-8"))

def _min(hhmm):
    h, m = hhmm.split(":")
    return int(h) * 60 + int(m)

def _plan(plan, tag):
    if isinstance(plan, list):
        return plan
    return plan["wochenende" if tag.weekday() >= 5 else "werktag"]

def zeiten(sid, tag):
    """Liste der Öffnungsintervalle [(von_min, bis_min)] des Studios an diesem Datum."""
    k = tag.isoformat()
    plan = None
    for a in _OZ["ausnahmen"]:
        if a["von"] <= k <= a["bis"] and sid in a:
            plan = a[sid]
    if plan is None and sid in _OZ["ferien"] and any(v <= k <= b for v, b in _OZ["ferienzeiten"]):
        plan = _OZ["ferien"][sid]
    if plan is None:
        plan = _OZ["regulaer"].get(sid, [])
    return [(_min(v), _min(b)) for v, b in _plan(plan, tag)]

def offen(sid, t):
    """True, wenn das Studio zum Zeitpunkt t (naive Ortszeit oder mit TZ) geöffnet ist."""
    m = t.hour * 60 + t.minute
    return any(v <= m < b for v, b in zeiten(sid, t.date()))
