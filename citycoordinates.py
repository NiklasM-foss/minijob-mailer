"""Wandelt einen Ortsnamen über Nominatim (OpenStreetMap) in Koordinaten um."""
import os
from dotenv import load_dotenv
import requests

load_dotenv()  # Einstellungen aus der Datei .env laden (hier nur DEBUG)


def get_coordinates(city):
    """Fragt Nominatim nach einem Ort.

    Rückgabe: (lat, lon) als Kommazahlen. Wenn kein Ort gefunden wird oder
    die Anfrage fehlschlägt, kommt (None, None) zurück.
    """
    # DEBUG=true in der .env schaltet zusätzliche Ausgaben im Terminal ein
    debug = os.getenv("DEBUG", "false").lower() == "true"

    headers = {
        # Nominatim verlangt einen eigenen User-Agent, sonst wird die Anfrage gesperrt
        "User-Agent": "MinijobMailerBot/1.0 (info@niklasmetzger.de)",
        "Referer": "https://github.com/NiklasM-foss/minijob-mailer",
    }

    try:
        response = requests.get(
            "https://nominatim.openstreetmap.org/search",
            params={"q": city, "format": "json", "limit": 1},  # nur der beste Treffer
            headers=headers,
            timeout=10,
        )
    except requests.exceptions.RequestException as e:
        print(f"Nominatim nicht erreichbar: {e}")
        return None, None

    if debug:
        print(f"Status Code: {response.status_code}")
        print(f"Response Text: {response.text}")

    if response.status_code != 200:
        print(f"Request failed or was blocked. Status code: {response.status_code}")
        return None, None

    try:
        json_data = response.json()
    except requests.exceptions.JSONDecodeError:
        print("Failed to decode response as JSON.")
        return None, None

    # Eine leere Liste bedeutet: Ort nicht gefunden
    if not json_data:
        print(f"No coordinates found for city: '{city}'")
        return None, None

    lat = float(json_data[0]["lat"])
    lon = float(json_data[0]["lon"])
    print(f"Latitude: {lat}, Longitude: {lon}")
    return lat, lon
