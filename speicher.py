"""Speichert die aktuelle Suche als JSON-Datei.

Die Datei ist zugleich Zwischenspeicher (dieselbe Suche muss nicht noch einmal
an Overpass geschickt werden) und Arbeitsstand der Weboberfläche (nachgetragene
Mail-Adressen, Vorlage, Freigaben).

Aufbau der Datei daten/suche.json:
{
  "ort": "löhne",
  "umkreis": 2.0,
  "vorlage": {"betreff": "...", "text": "..."},
  "betriebe": [
    {"name": "...", "address": "...", "email": "...", "website": "...",
     "freigegeben": false}
  ]
}
"""
import json
import os

ORDNER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "daten")
DATEI = os.path.join(ORDNER, "suche.json")


def lade_suche():
    """Gibt die gespeicherte Suche als Dictionary zurück oder None, wenn es keine gibt."""
    if not os.path.exists(DATEI):
        return None
    try:
        with open(DATEI, encoding="utf-8") as datei:
            return json.load(datei)
    except (OSError, json.JSONDecodeError) as e:
        print(f"Gespeicherte Suche ist nicht lesbar: {e}")
        return None


def speichere_suche(suche):
    """Schreibt die Suche in die JSON-Datei."""
    os.makedirs(ORDNER, exist_ok=True)
    with open(DATEI, "w", encoding="utf-8") as datei:
        json.dump(suche, datei, ensure_ascii=False, indent=2)


def neue_suche(ort, umkreis, betriebe, vorlage=None):
    """Baut aus einem frischen Suchergebnis den Arbeitsstand und speichert ihn."""
    for betrieb in betriebe:
        betrieb["freigegeben"] = False
    suche = {
        "ort": ort,
        "umkreis": umkreis,
        "vorlage": vorlage or {"betreff": "", "text": ""},
        "betriebe": betriebe,
    }
    speichere_suche(suche)
    return suche


def freigegebene_betriebe():
    """Gibt alle Betriebe zurück, deren Mail freigegeben wurde (Übergabe an den Versand)."""
    suche = lade_suche()
    if suche is None:
        return []
    return [b for b in suche["betriebe"] if b["freigegeben"]]
