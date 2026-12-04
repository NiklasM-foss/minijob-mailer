# Minijob Mailer

Ein Python-Projekt für die Suche nach Betrieben in der Nähe eines Orts.
Das Programm ermittelt Koordinaten über OpenStreetMap, sucht passende Betriebe
über Overpass und kann über eine lokale SMTP-Konfiguration eine Testmail senden.

Das Projekt entsteht als Schulprojekt am Berufskolleg Lübbecke
(FOS Informatik, freies Projekt im Zweierteam).
Entwickelt wird das Projekt von Misha (Mykhailo Panchenko) und Niklas (Niklas Metzger).

## Team

| Person | Schwerpunkt |
|---|---|
| Niklas Metzger | Betriebssuche über OpenStreetMap, Konsolenprogramm |
| Mykhailo Panchenko | Mail-Versand über SMTP |

## Aktueller Funktionsumfang

- Ort über die Nominatim-API in Koordinaten umwandeln
- Betriebe in einem frei wählbaren Umkreis über Overpass suchen
- Name, Adresse, Website und E-Mail-Adresse der gefundenen Einträge anzeigen
- Weboberfläche im Browser: suchen, fehlende Mail-Adressen von Hand nachtragen,
  Mail-Vorlage eingeben, Vorschau ansehen und jede Mail einzeln freigeben
- Die letzte Suche wird als JSON-Datei gespeichert und muss nicht neu geladen werden
- Eine Testmail über Gmail-SMTP versenden

| Datei | Aufgabe |
|---|---|
| `citycoordinates.py` | Ermittelt Längen- und Breitengrad für einen Ortsnamen |
| `overpass_search.py` | Sucht Shops und ausgewählte Gastronomie-/Dienstleistungseinträge |
| `app.py` | Weboberfläche mit Flask: Suche, Betriebsliste, Vorlage, Vorschau und Freigabe |
| `speicher.py` | Speichert die aktuelle Suche mit Vorlage und Freigaben in `daten/suche.json` |
| `templates/`, `static/` | HTML-Seiten und Stylesheet der Weboberfläche |
| `main.py` | Konsolenprogramm zum Zusammenspiel von Orts- und Betriebssuche |
| `test.py` | Sendet eine einfache Testmail an die konfigurierte Adresse |

## Voraussetzungen

- Python 3
- Internetzugang
- Für den Mail-Test: ein Gmail-Konto mit App-Passwort

## Installation

```bash
git clone https://github.com/NiklasM-foss/minijob-mailer.git
cd minijob-mailer

python -m venv .venv
```

Virtuelle Umgebung aktivieren:

```bash
# Linux / macOS
source .venv/bin/activate

# Windows (PowerShell)
.venv\Scripts\Activate.ps1
```

Abhängigkeiten installieren:

```bash
python -m pip install -r requirements.txt
```

## Konfiguration

Die Zugangsdaten gehören in eine lokale `.env`-Datei im Projektordner.
Diese Datei ist über `.gitignore` vom Repository ausgeschlossen.

```bash
cp .env.example .env
```

`DEBUG=false`

`SMTP_USER=deine.adresse@gmail.com`

`SMTP_PASS=dein-app-passwort`

| Variable | Bedeutung |
|---|---|
| `DEBUG` | Bei `true` gibt `citycoordinates.py` zusätzliche Debug-Ausgaben aus |
| `SMTP_USER` | Gmail-Adresse für den SMTP-Login und Empfänger der Testmail |
| `SMTP_PASS` | Gmail-App-Passwort, nicht das normale Konto-Passwort |

Das App-Passwort muss in den Google-Kontoeinstellungen in der zweistufigen
Verifizierung erstellt werden. Den Namen des Gmail-Kontos nicht in
öffentliche Repositories oder Commits aufnehmen.

## Starten

Weboberfläche:

```bash
python app.py
```

Danach im Browser `http://127.0.0.1:5000` öffnen. Eine Suche kann bis zu einer
Minute dauern. Das Ergebnis liegt danach in `daten/suche.json`. Dieser Ordner
bleibt lokal und wird nicht ins Repository hochgeladen.

Der Versand der freigegebenen Mails ist noch nicht eingebaut. Auch die
Platzhalter der Vorlage werden in der Vorschau noch nicht ausgefüllt.

Betriebssuche im Konsolenmodus:

```bash
python main.py
```

Das Programm fragt zuerst einen Ort und danach den Umkreis in Kilometern ab.
Ohne Umkreisangabe wird standardmäßig ein Radius von 2 km verwendet.

Testmail senden:

```bash
python test.py
```

Bei Erfolg zeigt das Programm `Gesendet`, bei einem Fehler `Fehler:` mit
der Fehlermeldung.

## Hinweise zu den APIs

- Nominatim wird für die Umwandlung von Ortsnamen verwendet.
- Overpass wird parallel über mehrere öffentliche API-Endpunkte abgefragt.
- Die Abfragen sollten nicht missbräuchlich oder in zu großer Häufigkeit
  wiederholt werden.
- Kartendaten werden von OpenStreetMap-Mitwirkenden bereitgestellt und stehen
  unter der Lizenz ODbL.

## Datenschutz und verantwortliche Nutzung

- `.env` nur lokal speichern und niemals committen.
- Die Testmail wird ausschließlich an `SMTP_USER` gesendet.
- Das Projekt sendet aktuell keine Bewerbungen an gefundene Betriebe.
- Vor dem Einsatz eines automatisierten Mailversands sollten Einwilligung,
  Datenschutz, Anbieterlimits und geltende Regeln geprüft werden.
