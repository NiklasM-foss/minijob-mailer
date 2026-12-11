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
| Niklas Metzger | Betriebssuche über OpenStreetMap, Weboberfläche (Suche, Mail-Adressen, Vorlage, Vorschau, Freigabe), README |
| Mykhailo Panchenko | Mail-Versand über SMTP, KI-Personalisierung der Mails, Versand-Warteschlange |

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
| `mailer.py` | `sende_mail()`: verschickt eine Mail über Gmail-SMTP |
| `warteschlange.py` | Verschickt eine Liste von Mails nacheinander mit Bestätigung, Pause und Limit (im Terminal) |
| `ki_personalisierung.py` | `personalisiere()`: lässt Betreff, Einleitung und Schluss je Betrieb von der NVIDIA-API schreiben |
| `test.py` | Sendet eine einfache Testmail an die konfigurierte Adresse |

## Voraussetzungen

- Python 3 (getestet mit Python 3.13)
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
| `NVIDIA_API_KEY` | Schlüssel für die NVIDIA-API, nur für die KI-Personalisierung nötig |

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

So wird das Tool bedient:

1. Ort und Umkreis eingeben und auf **Suchen** klicken.
2. In der Liste fehlende Mail-Adressen von Hand nachtragen und **Speichern**.
   Der Link **Nur Betriebe mit Mail-Adresse zeigen** blendet den Rest aus.
3. Unter **Vorlage** Betreff und Text der Mail eingeben.
4. Bei einem Betrieb auf **Vorschau** klicken, die Mail prüfen und **freigeben**.
   Mit **Nächster Betrieb** geht es weiter.

Ändert man danach die Vorlage oder eine Mail-Adresse, wird die Freigabe
zurückgenommen, weil sich die Mail geändert hat. Eine neue Suche ersetzt die
gespeicherte. Der Haken **Neu von OpenStreetMap laden** erzwingt eine neue
Abfrage, auch wenn dieselbe Suche schon gespeichert ist.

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

## Projektstand

| Teil | Stand |
|---|---|
| Ortssuche und Betriebssuche | fertig |
| Weboberfläche: Suche, Mail-Adressen nachtragen, Vorlage, Vorschau, Freigabe | fertig |
| KI-Personalisierung (`ki_personalisierung.py`) | fertig als Funktion, in der Vorschau noch nicht eingebaut |
| Versand mit Pause und Limit (`mailer.py`, `warteschlange.py`) | läuft im Terminal, noch nicht an die Freigaben der Weboberfläche angeschlossen |
| Versand und Statusanzeige in der Weboberfläche | offen |

Die Vorschau zeigt die Vorlage im Moment unverändert. Die Stelle, an der die
Personalisierung eingebaut wird, ist die Funktion `fuelle_vorlage` in `app.py`.
Die freigegebenen Betriebe liefert `speicher.freigegebene_betriebe()`.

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
