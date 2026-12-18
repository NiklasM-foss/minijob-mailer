import json
import os

import requests
from dotenv import load_dotenv

# Einstellungen
load_dotenv()
API_KEY = os.getenv("NVIDIA_API_KEY")
URL = "https://integrate.api.nvidia.com/v1/chat/completions"
MODELL = "nvidia/nemotron-3-ultra-550b-a55b"

# Regeln für die KI
REGELN = """Du schreibst kurze Bewerbungs-E-Mails für Minijobs auf Deutsch.
Schreibe NUR:
- einen Betreff
- eine Einleitung: "Sehr geehrte Damen und Herren," + 1-2 Sätze über die Firma
- einen Schluss: 1-2 Sätze (z. B. Angebot zum Probearbeiten)
Erfinde nichts. Wiederhole nichts aus dem Text des Bewerbers.
Du kennst nur die Angaben unter "Firma". Schreibe nichts über Ruf, Lage, Atmosphäre oder Angebot, wenn es dort nicht steht.
Es gibt keine Stellenanzeige und der Bewerber kennt die Firma nicht: frage höflich, ob sie eine Aushilfe brauchen.
Antworte nur mit JSON: {"betreff": "...", "einleitung": "...", "schluss": "..."}"""


def personalisiere(betrieb, haupttext):
    """betrieb: ein Betrieb aus overpass_search, z. B.
    {"name": "Café X", "address": "...", "email": "...", "website": "..."}
    Gibt Betreff und fertigen Mailtext zurück."""

    # Betrieb infos
    firma = "Name: " + betrieb["name"] + "\nAdresse: " + betrieb["address"]

    aufgabe = "Firma:\n" + firma + "\n\nText des Bewerbers:\n" + haupttext

    teile = None  # bleibt None, wenn die KI keine brauchbare Antwort liefert

    # KI fragen, höchstens 2 Versuche
    for versuch in range(2):
        antwort = requests.post(
            URL,
            headers={"Authorization": "Bearer " + API_KEY},
            json={
                "model": MODELL,
                "messages": [
                    {"role": "system", "content": REGELN},
                    {"role": "user", "content": aufgabe},
                ],
            },
            timeout=120,
        )
        ki_text = antwort.json()["choices"][0]["message"]["content"]

        # Antwort prüfen: gültiges JSON mit allen drei Feldern?
        try:
            gefunden = json.loads(ki_text)
        except json.JSONDecodeError:
            gefunden = {}
        if isinstance(gefunden, dict) and "betreff" in gefunden and "einleitung" in gefunden and "schluss" in gefunden:
            teile = gefunden
            break  # gute Antwort -> fertig

    # Auch der zweite Versuch war schlecht -> klare Fehlermeldung
    if teile is None:
        raise ValueError("KI-Antwort unbrauchbar:\n" + ki_text)

    # Mail zusammenbauen
    text = (
        teile["einleitung"] + "\n\n"
        + haupttext + "\n\n"
        + teile["schluss"] + "\n\n"
        + "Mit freundlichen Grüßen"
    )
    return {"betreff": teile["betreff"], "text": text}


# Test
if __name__ == "__main__":
    with open("haupttext.txt", encoding="utf-8") as datei:
        haupttext = datei.read().strip()

    beispiel = {
        "name": "Café Sonnenschein",
        "address": "Hauptstraße 1, 32312 Lübbecke",
        "email": None,
        "website": None,
    }

    mail = personalisiere(beispiel, haupttext)
    print("Betreff:", mail["betreff"])
    print("-" * 40)
    print(mail["text"])
