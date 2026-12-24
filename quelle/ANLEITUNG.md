# Anleitung für Änderungen am Puls-Cockpit

Für Claude (oder jeden, der weiterbaut). Der Besitzer schreibt auf Deutsch, was er anders haben möchte; er programmiert nicht selbst. Alle Texte in der App sind deutsch, einfach und per Du.

## Wo die App liegt

- Repository: `officeraziel2026-arch/puls_cockpit`, Zweig `main`.
- Adresse: https://officeraziel2026-arch.github.io/puls_cockpit/ (GitHub Pages, Zweig `main`, Ordner `/ (root)`).

- Google-Zugang für das Armband: Projekt `pulscockpit` in der Google Cloud Console. Startseite ist die Adresse oben, Datenschutzerklärung `…/datenschutz.html` (Vorlage `quelle/src/datenschutz.html`). Ändert sich, welche Daten die App wohin schickt, dann auch diese Seite anpassen.

## Aufbau des Repositorys

- **Hauptordner**: die fertige App, so wie GitHub Pages sie ausliefert. Nie von Hand ändern.
- **quelle/src/page.html**: Seite und Aussehen. **quelle/src/js/*.js**: Programm in nummerierten Teilen, werden in dieser Reihenfolge zusammengesetzt. **quelle/src/shim.js**: Speicher, KI-Zugang, Service Worker, Updates.
- **quelle/data/**: `curated.txt` (Alltagsliste), `build_data.py` (macht daraus und aus `roh/` die Dateien `foods.json` und `bls.json`), `studies_src.py` mit `studien_db.json` (Studienseite), `news.json` („Neu in dieser Version“), `studie_holen.py` (holt eine Studie von PubMed). **quelle/assets/verses.js**: Bibelverse (`V` reihum, `F` für Festtage).
- **quelle/test/**: Prüfungen mit nachgemachtem Google und künstlicher Kamera.
- **quelle/build.py**: baut `app/` (für das iPhone) und `claude/` (abgespeckte Fassung als Claude-Artefakt).

## Eine Änderung ausliefern

1. In `quelle/src` oder `quelle/data` ändern.
2. In `quelle/data/news.json` oben einen Eintrag mit dem heutigen Datum ergänzen: `["2026.12.24",["Kurzer Satz.","Noch einer."]]`. Höchstens 8 kurze Sätze, die ersten drei sind sofort sichtbar. Gab es an dem Tag schon einen, dann `2026.12.24b`, `2026.12.24c` …
3. `python3 quelle/build.py --test`, dann `python3 quelle/test/alle.py beide schnell`. Bei größeren Änderungen ohne `schnell`.
4. `python3 quelle/veroeffentlichen.py`: prüft das Update von der jetzt veröffentlichten Fassung und legt die neue in den Hauptordner.
5. `git add -A && git commit -m "…" && git push`.
6. Dem Besitzer sagen: App öffnen, sie lädt die neue Version von allein (bis zu zehn Minuten später). Sonst Mehr → „Nach Update suchen“.

Voraussetzungen: Python mit `playwright` (Chromium und WebKit), `pillow`, `numpy`; `node`; für `qr.py` auch `ffmpeg`.

## Regeln, damit nie Daten verloren gehen

- Die Daten hängen an der Adresse. Adresse, Repository-Name und Pages-Einstellung nicht ändern.
- Namen im Speicher nicht umbenennen: IndexedDB `pulscockpit` mit `docs`, `kv`, `photos`, `prods`; localStorage `pulscockpit.v1` und alle `pc.*`.
- Neue Felder nur ergänzen, mit Vorgabe für alte Stände. Alles, was gelesen wird, geht durch `clean`, `cleanProf`, `cleanEntry`, `cleanWork` in `03-storage-sync.js`: Dort jedes neue Feld eintragen, sonst wird es beim Laden entfernt.
- Vor jedem Update legt die App selbst eine Sicherung an (`26-updates-sicherungen.js`). Diesen Weg nicht umgehen.
- Vor `L.up` (gesetzt in `start()`, sobald die Daten geladen sind) darf nichts speichern, zeichnen oder rechnen. Vorher ist `S` leer. Wer einen neuen Einstieg baut (Ereignis, Zeitgeber), prüft `L.up` zuerst.
- Schlüssel und Anmeldungen (`pc.key`, `pc.gh`) nie in Backups, Fehlermeldungen oder ins Repository schreiben. Nie im Chat danach fragen.

## Gut zu wissen

- `/*VERSION*/`, `/*FOODS*/`, `/*STUDIES*/`, `/*NEWS*/`, `/*VERSES*/` ersetzt der Bau. Die Zahl der Studien zählt er selbst.
- Der Service Worker installiert eine Version nur, wenn die Seite dazu passt. So stört ein halb fertiger Upload nicht.
- Tests greifen über `window.__T("Ausdruck")` in die App; das gibt es nur in der Testfassung.
- Etiketten (`13b-etikett.js`): Die KI schreibt nur ab, was gedruckt ist (Name, Menge, Einheit, Prozent NRV). Umgerechnet und gegen die Prozentangaben geprüft wird in `labV` und `labOk`. Nie die KI rechnen lassen. Werte von Präparaten aus Open Food Facts nicht verwenden, sie sind oft falsch.
- Körperfett-Ziele, Kalorien und Nahrungsergänzung haben bewusste Untergrenzen und Obergrenzen (`FLOOR`, `kcalTarget`, `UL`). Nicht aufweichen.
- Zahlen und Aussagen brauchen eine Quelle in `studies_src.py`, mit ehrlicher Genauigkeit.
- Übertragung vom Computer (`34-uebertragen.js`): Der QR-Code ist `<Adresse>#pc1=Client-ID~Client-Secret~KI-Schlüssel~Google-Anmeldung`. Gelesen wird er nur vom Scanner in der App oder über „Kopierten Code einfügen“. Öffnet jemand die Adresse direkt (iPhone-Kamera), erklärt die App nur den Weg und übernimmt nichts, damit kein fremder Link Zugänge austauschen kann.
- Am 24.12.2026 mit echtem Google-Zugang und echten Werten vom Fitbit Air geprüft (Chrome am Computer, alle Datenarten ohne Fehler). Die Übertragung aufs iPhone 16 und die Foto-Erkennung dort hat der Besitzer am selben Tag selbst ausprobiert, beides ging.
- KI mit echtem kostenlosem Schlüssel, 24.12.2026: `gemini-helium` und `gemini-4-hydrogen` antworteten auf ein Essensfoto in 8 bis 14 Sekunden und erkannten alles, der Coach (kurzes Nachdenken) in 2 bis 3 Sekunden. `gemini-3.8-flash` war stark überlastet (503 erst nach 15 bis 31 Sekunden, einmal 77 Sekunden bis zur Antwort). Die Lite-Modelle schätzten Mengen unbrauchbar. Deshalb die Reihenfolge in `rank`, das parallele Nachfragen (`HEDGE`) und der zweite Anlauf der guten Modelle vor einem kleinen.
- Kostenlos je Modell und Tag (Projekt des Besitzers, Dezember 2026): 20 Anfragen bei den guten Modellen, 500 bei den Lite-Modellen, 14.400 bei Gemma 4. Google ändert Modellnamen oft: `RK` und `rank` in `shim.js` prüfen, wenn die KI langsam wird.
- Ein 403 von Google heißt nicht „falscher Schlüssel“, sondern „dieses Modell oder Projekt darf nicht“.
- Pistenmodus: `35-piste.js` rechnet (nur Zahlen, prüfbar mit `test/pistesim.py`), `35b-piste-live.js` zeichnet auf, `35c-piste-ansicht.js` zeigt, speichert und liest Dateien. Eine Web-App bekommt Standort und Sensoren nur, solange sie offen ist und der Bildschirm an ist. Darum der schwarze Taschen-Bildschirm. Rohpunkte liegen alle 30 Sekunden in `kv` als `pst-<id>-<Nummer>`, die fertige Spur als `pt-<id>`, die Zahlen im Training unter `w.ps`. Stand 24.12.2026 nur mit nachgemachten Tagen geprüft, noch nicht auf einer echten Piste.
- Persönliches (`36-persoenlich.js`): Notizen `prof.me`, Abneigungen `prof.no`, eigene Merkmale `prof.jx` (Schlüssel `x1`, `x2` … nie neu vergeben, Gelöschte behalten `off`). Muster vergleichen Tage mit und ohne ein Merkmal über einen Zufallstest mit fester Startzahl; „deutlich“ erst nach Bonferroni. Nicht lockerer machen.
- Trainingsvorschlag: `22c-vorschlag.js`, liegt während der Einheit in `pc.gym` (`pl`), abgeschaltet mit `pc.gpv` = `0`.
- Morgen- und Abend-Check: `36b-tagescheck.js`. Zwischen 0 und 4 Uhr gehört der Abend-Check zum Vortag.
- Hautplan: `37-hautplan.js`, gespeichert in `care` (`hz` Ziele, `h0` Start, `hs` Abende, `hp` Pause bis). Regeln: nie zwei Wirkstoff-Abende nacheinander, nie Retinoid und Säure am selben Abend, unter 18 keine Wirkstoffe. Leons Tipps stehen als Gruppe in `studies_src.py`; das Urteil ist das erste Wort der Genauigkeit. Nur aufnehmen, was er nachweislich gesagt hat, und keine Marken empfehlen.
- Sauna (`21c-sauna.js`) und Spende (`21b-spende.js`): Tabellen oben in der Datei, Quellen in `studies_src.py`. Aufgusszeiten vom Pfitzenmeier Karlsruhe ändern sich, dann `AUF` anpassen.
- Schlüsselfelder nie als `type="password"`: Der Browser speichert sonst einen Schlüssel und füllt damit alle solchen Felder aus. So ist am 24.12.2026 das Client-Secret als KI-Schlüssel aufs iPhone gelangt. Klasse `sec` verdeckt den Text auch so.
