# Sportforum-Auslastung

Erfasst alle 15 Minuten per GitHub Actions (angestoßen von cron-job.org), wie viele Personen in den Studios des TV Jahn Rheine trainieren (Sportforum und Sportpark).

- Quelle: `https://www.tvjahnrheine.de/_media/themes/1/layout/auslastung.php` (wird auf https://www.tvjahnrheine.de/de/fitness/studios/ angezeigt)
- Daten: `data/auslastung.csv`
  - `abgerufen`: Zeitpunkt des Abrufs (Europe/Berlin)
  - `stand_quelle`: Zeitstempel der Quelle (wird dort offenbar nur alle ~15 min aktualisiert)
  - `studio_id`: 4 = Sportpark, 5 = Sportforum
  - `personen`: Anzahl Trainierender
- Zeitplan: `.github/workflows/track.yml` (Cron `7,22,37,52 * * * *` UTC, alle 15 min; GitHub startet geplante Läufe oft mit Verzögerung). Manuell: Actions → "Auslastung erfassen" → Run workflow.

## Seite

`index.html` (GitHub Pages): letzter Wert, Erwartung für jetzt und eine 24-Stunden-Uhr mit Tagesverläufen (grau), Durchschnitt des Wochentags (grün) und heute (blau). `#demo` am Ende der URL zeigt simulierte Daten.
