# Puls-Cockpit

Private Fitness-App für das iPhone: Erholung, Training, Schlaf, Essen mit allen Nährstoffen, Körper, Haut und Zähne, Tagesplan, Coach und ein Bibelvers am Morgen. Läuft ohne Abo, ohne Claude-Konto und ohne eigenen Server.

## Auf das iPhone bringen

Die App braucht eine Internetadresse. Such dir **einen** Weg aus und bleib dabei: Die Daten hängen an der Adresse.

**Mit GitHub (empfohlen, Updates kommen dann von allein)**

1. Auf github.com ein kostenloses Konto anlegen.
2. Neues Repository anlegen, Sichtbarkeit **Public**. Den Namen danach nicht mehr ändern, er ist Teil der Adresse.
3. Claude auf GitHub für dieses Repository freischalten (github.com/apps/claude) und GitHub in Claude verbinden. Claude lädt die Dateien hoch.
4. Im Repository: Settings → Pages → Branch `main`, Ordner `/ (root)` → Save.
5. Nach ein bis zwei Minuten `https://DEINNAME.github.io/REPOSITORY/` am Computer öffnen und den gezeigten Code mit der iPhone-Kamera scannen. In **Safari** dann: Teilen → Zum Home-Bildschirm.

Öffentlich ist dabei nur das leere Programm. Deine Werte, Fotos und Schlüssel liegen nur auf deinem iPhone.

**Mit Cloudflare (ohne GitHub, Updates von Hand)**

1. Auf dash.cloudflare.com kostenlos anmelden: Workers & Pages → Create application → Get started → Drag and drop your files.
2. Namen eingeben, `Puls-Cockpit-App.zip` auswählen, Deploy site.
3. `https://NAME.pages.dev` in Safari öffnen → Teilen → Zum Home-Bildschirm.

Neue Version: im selben Projekt „Create a new deployment“ und die neue ZIP hochladen. Dieses Projekt lässt sich später nicht auf GitHub umstellen.

Wichtig: Erst auf den Home-Bildschirm legen, dann einrichten. Safari und das App-Symbol haben getrennte Speicher.

## Updates

Die App prüft beim Öffnen, ob es eine neue Version gibt, sichert vorher alles und lädt sie von allein. Deine Daten bleiben. Unter Mehr → Daten kannst du jeden gesicherten Stand zurückholen, unter Mehr → „Nach Update suchen“ von Hand prüfen.

## Einrichten

- **KI (freiwillig, kostenlos):** Mehr → KI. Einmal einen Schlüssel auf aistudio.google.com/apikey erstellen und einfügen. Ohne Schlüssel laufen Suche, Strichcode, Kamera-Puls, Tagesplan und alle Auswertungen trotzdem.
- **Fitbit Air (freiwillig, kostenlos):** Mehr → Armband. Einmalig etwa zehn Minuten, danach kommen Schlaf, HRV, Puls, Schritte und Trainings von allein aus Google Health.
- **Am Computer einrichten:** Dieselbe Adresse am Computer öffnen, dort die Zugänge eintragen und bei Google anmelden. Danach alles mit einem QR-Code aufs iPhone holen, gescannt in der App, nicht mit der Kamera.

## Daten

- Alles liegt nur auf dem Gerät. In diesem Ordner stehen keine persönlichen Daten.
- Backup: Mehr → Daten → Als Datei sichern, am besten in iCloud Drive. Löschst du das App-Symbol, löscht iOS auch die Daten.
- Mit der KI gehen Fotos, Fragen und die nötigen Werte an Google. Die App redet sonst nur mit Google Health, Open Food Facts und auf der Piste mit Open-Meteo (Wetter, Standort auf rund 1 km gerundet).
- Nur für dich selbst gedacht: Google erlaubt den kostenlosen KI-Zugang in der EU nicht für Apps, die man an andere weitergibt.

## Grenzen

Keine App misst zu 100 % genau. Zu jedem Wert steht unter Mehr → Studien, wie er berechnet wird und wie groß der bekannte Fehler ist. Kein Medizinprodukt, keine Diagnose. Nicht von Google, Fitbit oder Whoop.

## Quellen und Lizenzen

- Nährwerte: Bundeslebensmittelschlüssel (BLS) 4.0, Max Rubner-Institut 2025, CC BY 4.0, https://doi.org/10.25826/Data20251217-134202-0. Geändert: auf 33 Nährwerte gekürzt, bei §FIX§ Lebensmitteln klare Fehlwerte berichtigt, §NUL§ Nullen mit der Bedeutung „unbekannt“ als fehlend markiert.
- §USDA§ Lebensmittel, die im BLS fehlen: USDA FoodData Central, SR Legacy (gemeinfrei).
- Marken und Strichcodes: Open Food Facts, ODbL 1.0.
- Strichcode-Leser: zxing-wasm (MIT) mit zxing-cpp (Apache 2.0).
- Schriften: Instrument Sans und Instrument Serif, SIL Open Font License 1.1.
- Bibelverse: Lutherbibel 1912 (gemeinfrei), teils als Ausschnitt, sechs Druckfehler der digitalen Vorlage berichtigt.
