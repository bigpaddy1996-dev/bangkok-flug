# Bangkok-Flugfinder (Condor, FRA ⇄ BKK, 21.08.–05.09.2027, 4 Personen)

Jeden Morgen holt ein Skript den günstigsten Condor-Direktflug (Hinflug abends) inkl. Aufgabegepäck
für 4 Personen und zeigt ihn in einer Handy-App an.

## Einrichten (ca. 15 Minuten)
1. **SerpApi-Key:** Konto auf https://serpapi.com anlegen (kostenloses Kontingent) und den API-Key kopieren.
2. **GitHub:** Konto anlegen, neues Repository erstellen (z. B. `bangkok-flug`) und alle Dateien dieses Ordners hochladen
   (auch den versteckten Ordner `.github`).
3. **Key hinterlegen:** Repository → Settings → Secrets and variables → Actions → *New repository secret*
   Name `SERPAPI_KEY`, Wert = dein Key.
4. **Schreibrechte:** Settings → Actions → General → Workflow permissions → *Read and write permissions*.
5. **Erster Lauf:** Tab *Actions* → "Täglicher Flugpreis-Check" → *Run workflow*.
6. **App aktivieren:** Settings → Pages → Branch `main`, Ordner `/docs` → Save.
   Nach ca. 1 Minute steht oben die Adresse (https://DEINNAME.github.io/bangkok-flug/).
7. **Aufs Handy:** Adresse im Handy-Browser öffnen → Teilen/Menü → *Zum Home-Bildschirm*.

## Hinweise
- Pro Tag werden ca. 5 Suchanfragen verbraucht (~150 im Monat). Prüfe, ob dein SerpApi-Tarif das abdeckt.
- Die Seite ist öffentlich erreichbar, enthält aber nur Flugpreise.
- Anpassen (Route, Daten, Personen): oben in `fetch_prices.py`.
- Gepäck: Google Flights kann nicht nach Aufgabegepäck filtern. Das Skript liest deshalb die Gepäckgebühren
  des Anbieters aus und rechnet sie auf den Preis. Ist keine Gebühr lesbar, zeigt die App eine Warnung.
  Immer vor der Buchung auf der Condor-Seite gegenprüfen (Tarif "Classic" statt "Light").
