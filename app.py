"""Weboberfläche des Minijob Mailers (Flask).

Seiten:
  /                        Suchformular
  /suche (POST)            Ort und Umkreis suchen, Ergebnis speichern
  /ergebnis                Betriebsliste, Mail-Adressen nachtragen
  /vorlage                 Betreff und Text der Mail-Vorlage
  /betrieb/<nr>            Vorschau einer Mail und Freigabe

Alles, was zwischen zwei Seitenaufrufen erhalten bleiben muss, steht in
daten/suche.json (siehe speicher.py).
"""
from flask import Flask, abort, redirect, render_template, request, url_for
import citycoordinates
import overpass_search
import speicher
import versand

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


def ist_mail_adresse(text):
    """Grobe Prüfung: genau ein @, davor etwas, dahinter eine Domain mit Punkt, keine Leerzeichen."""
    if " " in text or text.count("@") != 1:
        return False
    name, domain = text.split("@")
    if name == "" or "." not in domain:
        return False
    return not domain.startswith(".") and not domain.endswith(".")


def fuelle_vorlage(text, betrieb, ort):
    """Einbaustelle für das Ausfüllen der Platzhalter (AP4, Misha).

    Bis die Vorlagen-Funktion aus AP4 da ist, zeigt die Vorschau den Text
    unverändert, also noch mit den Platzhaltern.
    """
    return text


def hole_suche_und_betrieb(nr):
    """Lädt die gespeicherte Suche und den Betrieb mit der Nummer nr (ab 0)."""
    suche = speicher.lade_suche()
    if suche is None or nr < 0 or nr >= len(suche["betriebe"]):
        abort(404)
    return suche, suche["betriebe"][nr]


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


# ---------------------------------------------------------------- Mail nachtragen, Vorlage, Vorschau, Freigabe (AP7)

@app.route("/betrieb/<int:nr>/mail", methods=["POST"])
def mail_speichern(nr):
    suche, betrieb = hole_suche_und_betrieb(nr)
    mail = request.form.get("email", "").strip()

    if mail and not ist_mail_adresse(mail):
        return zeige_ergebnis(suche, fehler=f"'{mail}' ist keine gültige Mail-Adresse ({betrieb['name']}).")

    neue_mail = mail or None
    if neue_mail != betrieb["email"]:
        betrieb["email"] = neue_mail
        betrieb["freigegeben"] = False  # die Freigabe galt für die alte Adresse
        betrieb["status"] = "offen"     # an die neue Adresse wurde noch nichts gesendet
        speicher.speichere_suche(suche)

    ziel = url_for("ergebnis", nur_mail=request.args.get("nur_mail"))
    return redirect(f"{ziel}#b{nr}")


@app.route("/vorlage", methods=["GET", "POST"])
def vorlage():
    suche = speicher.lade_suche()
    if suche is None:
        return redirect(url_for("index"))

    hinweis = None
    if request.method == "POST":
        neu = {
            "betreff": request.form.get("betreff", "").strip(),
            "text": request.form.get("text", "").replace("\r\n", "\n").strip(),
        }
        if neu != suche["vorlage"]:
            suche["vorlage"] = neu
            # Freigegeben wurde der alte Text, deshalb gelten die Freigaben nicht mehr
            for betrieb in suche["betriebe"]:
                betrieb["freigegeben"] = False
            speicher.speichere_suche(suche)
            hinweis = "Vorlage gespeichert. Alle Freigaben wurden zurückgesetzt."
        else:
            hinweis = "Keine Änderung."

    return render_template("vorlage.html", suche=suche, hinweis=hinweis)


@app.route("/betrieb/<int:nr>")
def vorschau(nr):
    suche, betrieb = hole_suche_und_betrieb(nr)
    vorlage = suche["vorlage"]

    # Was fehlt noch, bevor diese Mail freigegeben werden darf?
    fehlt = []
    if not betrieb["email"]:
        fehlt.append("eine Mail-Adresse für diesen Betrieb")
    if not vorlage["betreff"]:
        fehlt.append("ein Betreff in der Vorlage")
    if not vorlage["text"]:
        fehlt.append("ein Text in der Vorlage")

    return render_template(
        "vorschau.html",
        suche=suche,
        nr=nr,
        betrieb=betrieb,
        betreff=fuelle_vorlage(vorlage["betreff"], betrieb, suche["ort"]),
        text=fuelle_vorlage(vorlage["text"], betrieb, suche["ort"]),
        fehlt=fehlt,
        letzte_nr=len(suche["betriebe"]) - 1,
    )


@app.route("/betrieb/<int:nr>/freigabe", methods=["POST"])
def freigabe(nr):
    suche, betrieb = hole_suche_und_betrieb(nr)
    vorlage = suche["vorlage"]

    if request.form.get("aktion") == "freigeben":
        # Ohne Adresse, Betreff und Text gibt es nichts freizugeben
        if betrieb["email"] and vorlage["betreff"] and vorlage["text"]:
            betrieb["freigegeben"] = True
    else:
        betrieb["freigegeben"] = False

    speicher.speichere_suche(suche)
    return redirect(url_for("vorschau", nr=nr))


# ---------------------------------------------------------------- Versand und Status (AP8)

@app.route("/versand")
def versand_seite():
    suche = speicher.lade_suche()
    if suche is None:
        return redirect(url_for("index"))

    # Nur die freigegebenen Betriebe interessieren hier
    zeilen = [b for b in suche["betriebe"] if b["freigegeben"]]
    anzahl = {"offen": 0, "gesendet": 0, "fehler": 0}
    for betrieb in zeilen:
        status = betrieb.get("status", "offen")
        anzahl[status] = anzahl.get(status, 0) + 1

    return render_template(
        "versand.html",
        suche=suche,
        zeilen=zeilen,
        anzahl=anzahl,
        laeuft=versand.laeuft,
        test_empfaenger=versand.TEST_EMPFAENGER,
        pause=versand.PAUSE_SEKUNDEN,
        limit=versand.TAGESLIMIT,
    )


@app.route("/versand/start", methods=["POST"])
def versand_start():
    suche = speicher.lade_suche()
    if suche is None:
        return redirect(url_for("index"))
    if versand.noch_zu_senden(suche):
        versand.starte_versand()
    return redirect(url_for("versand_seite"))


# 3. Die App starten
if __name__ == "__main__":
    app.run(debug=True)
