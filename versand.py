import os
import threading
import time

import speicher
from mailer import sende_mail
from warteschlange import PAUSE_SEKUNDEN, TAGESLIMIT

# Nur zum Testen: Ist das gesetzt, gehen ALLE Mails an diese Adresse (z. B. die eigene)
TEST_EMPFAENGER = os.getenv("TEST_EMPFAENGER")

laeuft = False  # True, solange der Versand im Hintergrund arbeitet


def zieladresse(betrieb):
    """Gibt zurück, wohin die Mail wirklich geht (im Testmodus an die eigene Adresse)."""
    return TEST_EMPFAENGER or betrieb["email"]


def noch_zu_senden(suche):
    """Nummern aller freigegebenen Betriebe, die noch nicht gesendet wurden."""
    nummern = []
    for nr, betrieb in enumerate(suche["betriebe"]):
        if betrieb["freigegeben"] and betrieb.get("status") != "gesendet":
            nummern.append(nr)
    return nummern


def versende(pause):
    """Schickt die freigegebenen Mails nacheinander und speichert den Status je Betrieb."""
    global laeuft
    try:
        suche = speicher.lade_suche()
        nummern = noch_zu_senden(suche)[:TAGESLIMIT]  # höchstens TAGESLIMIT Mails

        for stelle, nr in enumerate(nummern):
            suche = speicher.lade_suche()  # frisch laden, falls sich etwas geändert hat
            betrieb = suche["betriebe"][nr]
            if not betrieb["freigegeben"]:
                continue  # inzwischen zurückgenommen

            try:
                sende_mail(zieladresse(betrieb), suche["vorlage"]["betreff"], suche["vorlage"]["text"])
                betrieb["status"] = "gesendet"
                betrieb["fehler"] = ""
            except Exception as fehler:
                betrieb["status"] = "fehler"
                betrieb["fehler"] = str(fehler)
            speicher.speichere_suche(suche)

            if stelle < len(nummern) - 1:  # nach der letzten Mail keine Pause
                time.sleep(pause)
    finally:
        laeuft = False


def starte_versand(pause=PAUSE_SEKUNDEN):
    """Startet den Versand in einem eigenen Thread. False, wenn schon einer läuft."""
    global laeuft
    if laeuft:
        return False
    laeuft = True
    threading.Thread(target=versende, args=(pause,), daemon=True).start()
    return True
