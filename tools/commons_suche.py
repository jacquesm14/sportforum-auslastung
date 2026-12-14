#!/usr/bin/env python3
"""Sucht frei lizenzierte Bilder auf Wikimedia Commons und lädt Vorschaubilder nach candidates/."""
import json, os, time, urllib.parse, urllib.request

API = "https://commons.wikimedia.org/w/api.php"
UA = {"User-Agent": "sportforum-auslastung/1.0 (https://github.com/jacquesm14/sportforum-auslastung)"}
FREI = ("cc0", "public domain", "pd", "cc by", "cc-by")
QUERIES = json.loads(os.environ.get("QUERIES", "{}"))
PRO = int(os.environ.get("PRO_SUCHE", "8"))
BREITE = int(os.environ.get("BREITE", "360"))
OUT = "candidates"

def get(params):
    url = API + "?" + urllib.parse.urlencode(params)
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        return json.load(r)

def main():
    os.makedirs(OUT, exist_ok=True)
    pfad = os.path.join(OUT, "manifest.json")
    manifest = json.load(open(pfad)) if os.path.exists(pfad) else []
    for key, q in QUERIES.items():
        if q.startswith("File:"):
            titel = [q]
        else:
            for versuch in range(6):
                res = get({"action": "query", "format": "json", "list": "search", "srsearch": q,
                           "srnamespace": 6, "srlimit": 40})
                if "error" not in res:
                    break
                time.sleep(8 * (versuch + 1))
            time.sleep(4)
            titel = [r["title"] for r in res.get("query", {}).get("search", [])]
            if not titel:
                print("Antwort:", json.dumps(res)[:600])
        pages = []
        for i in range(0, len(titel), 5):
            data = get({"action": "query", "format": "json", "prop": "imageinfo", "titles": "|".join(titel[i:i + 5]),
                        "iiprop": "url|extmetadata|mime|size", "iiurlwidth": BREITE})
            byt = {pg["title"]: pg for pg in data.get("query", {}).get("pages", {}).values()}
            pages += [byt[t] for t in titel[i:i + 5] if t in byt]
        print(key, "Treffer", len(titel))
        n = 0
        for p in pages:
            ii = (p.get("imageinfo") or [{}])[0]
            meta = ii.get("extmetadata", {})
            lic = meta.get("LicenseShortName", {}).get("value", "")
            if not any(lic.lower().startswith(f) for f in FREI):
                continue
            thumb = ii.get("thumburl")
            if not thumb:
                continue
            ext = ".png" if ii.get("mime") == "image/png" else ".jpg"
            name = f"{key}-{n:02d}{ext}"
            try:
                with urllib.request.urlopen(urllib.request.Request(thumb, headers=UA), timeout=30) as r:
                    open(os.path.join(OUT, name), "wb").write(r.read())
            except Exception as e:
                print("Fehler", thumb, e); continue
            manifest = [m for m in manifest if m["datei"] != name]
            manifest.append({"datei": name, "titel": p["title"], "lizenz": lic,
                             "urheber": meta.get("Artist", {}).get("value", "")[:300],
                             "original": ii.get("url"), "seite": ii.get("descriptionurl"),
                             "mime": ii.get("mime"), "breite": ii.get("width"), "hoehe": ii.get("height")})
            n += 1
            if n >= PRO:
                break
        print(key, n)
    json.dump(manifest, open(pfad, "w"), ensure_ascii=False, indent=1)

if __name__ == "__main__":
    main()
