from flask import Flask, render_template, request
import citycoordinates
import overpass_search

# 1. Das App-Objekt erstellen
app = Flask(__name__)

# 2. Eine Route für die Startseite (/) definieren
@app.route("/")
def index():
    return render_template("suche.html")

@app.route("/suche", methods=["POST"])
def suche():
    city = request.form.get("ort")
    radius = float(request.form.get("umkreis"))
    
    # Koordinaten ermitteln
    lat, lon = citycoordinates.get_coordinates(city)
    
    # Betriebe über Overpass API abrufen (sollte eine Liste zurückgeben)
    betriebe = overpass_search.get_businesses_in_radius(lat, lon, radius)
    
    # Daten an das Template übergeben
    return render_template(
        "ergebnis.html", 
        betriebe=betriebe, 
        ort=city, 
        umkreis=radius
    )

# 3. Die App starten
if __name__ == "__main__":
    app.run(debug=True)