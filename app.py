from flask import Flask, redirect, render_template, request, url_for
import citycoordinates
import overpass_search
import speicher

# 1. Das App-Objekt erstellen
app = Flask(__name__)

STANDARD_UMKREIS = 2.0
MAX_UMKREIS = 10.0  # km, größere Abfragen belasten die öffentlichen Overpass-Server zu stark


# ---------------------------------------------------------------- Hilfsfunktionen

def lese_umkreis(text):
    """Macht aus der Formulareingabe eine Kommazahl in km. Bei Unsinn gilt der Standardwert."""
    try:
        umkreis = float((text or "").replace(",", "."))
    except ValueError:
        return STANDARD_UMKREIS
    if umkreis <= 0:
        return STANDARD_UMKREIS
    return min(umkreis, MAX_UMKREIS)


def zeige_ergebnis(suche, fehler=None):
    """Rendert die Ergebnisliste. nur_mail=1 in der Adresse blendet Betriebe ohne Mail aus."""
    nur_mail = request.args.get("nur_mail") == "1"
    zeilen = []
    for nr, betrieb in enumerate(suche["betriebe"]):
        if nur_mail and not betrieb["email"]:
            continue
        zeilen.append((nr, betrieb))
    return render_template(
        "ergebnis.html",
        suche=suche,
        zeilen=zeilen,
        nur_mail=nur_mail,
        anzahl_mail=len([b for b in suche["betriebe"] if b["email"]]),
        anzahl_frei=len([b for b in suche["betriebe"] if b["freigegeben"]]),
        fehler=fehler,
    )


# ---------------------------------------------------------------- Suche (AP6)

# 2. Eine Route für die Startseite (/) definieren
@app.route("/")
def index():
    return render_template("suche.html", letzte=speicher.lade_suche())


@app.route("/suche", methods=["POST"])
def suche():
    letzte = speicher.lade_suche()

    city = request.form.get("ort", "").strip()
    if not city:
        return render_template("suche.html", letzte=letzte, fehler="Bitte gib einen Ort ein.")
    radius = lese_umkreis(request.form.get("umkreis"))
    neu_laden = request.form.get("neu_laden") == "1"

    # Dieselbe Suche liegt schon als JSON-Datei vor: nicht noch einmal Overpass fragen
    if (letzte is not None and not neu_laden
            and letzte["ort"].lower() == city.lower() and letzte["umkreis"] == radius):
        return redirect(url_for("ergebnis"))

    # Koordinaten ermitteln
    lat, lon = citycoordinates.get_coordinates(city)
    if lat is None or lon is None:
        return render_template("suche.html", letzte=letzte, ort=city,
                               fehler=f"Der Ort '{city}' wurde nicht gefunden.")

    # Betriebe über Overpass API abrufen (gibt eine Liste zurück)
    betriebe = overpass_search.get_businesses_in_radius(lat, lon, radius)
    if not betriebe:
        # Die gespeicherte Suche bleibt in diesem Fall unverändert
        return render_template(
            "suche.html", letzte=letzte, ort=city,
            fehler="Keine Betriebe gefunden. Entweder gibt es im Umkreis keine, "
                   "oder die Overpass-Server sind gerade nicht erreichbar.")

    # Ergebnis speichern, die Vorlage aus der letzten Suche bleibt erhalten
    vorlage = letzte["vorlage"] if letzte is not None else None
    speicher.neue_suche(city, radius, betriebe, vorlage)
    return redirect(url_for("ergebnis"))


@app.route("/ergebnis")
def ergebnis():
    suche = speicher.lade_suche()
    if suche is None:
        return redirect(url_for("index"))
    return zeige_ergebnis(suche)


# 3. Die App starten
if __name__ == "__main__":
    app.run(debug=True)
