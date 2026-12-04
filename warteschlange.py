import time

from mailer import sende_mail

PAUSE_SEKUNDEN = 60  # Wartezeit zwischen zwei Mails
TAGESLIMIT = 20      # höchstens so viele Mails pro Programmstart


def verschicke_alle(mails):
    """mails: Liste von Mails, jede so:
    {"empfaenger": "...", "betreff": "...", "text": "..."}
    Jede Mail wird vorher angezeigt und muss mit j freigegeben werden."""
    gesendet = 0

    for mail in mails:
        # Limit erreicht -> aufhören
        if gesendet >= TAGESLIMIT:
            print("Tageslimit erreicht, der Rest wird nicht gesendet.")
            break

        # Vorschau zeigen
        print("=" * 40)
        print("An:", mail["empfaenger"])
        print("Betreff:", mail["betreff"])
        print()
        print(mail["text"])
        print("=" * 40)

        # Freigabe abfragen
        if input("Senden? (j/n) ") != "j":
            mail["status"] = "übersprungen"
            continue

        # Senden
        try:
            sende_mail(mail["empfaenger"], mail["betreff"], mail["text"])
            mail["status"] = "gesendet"
            gesendet += 1
            print("Gesendet.")
        except Exception as fehler:
            mail["status"] = "fehler"
            print("Fehler:", fehler)
            continue

        # Pause vor der nächsten Mail
        print("Warte", PAUSE_SEKUNDEN, "Sekunden ...")
        time.sleep(PAUSE_SEKUNDEN)

    return mails


# Test: nur wenn man diese Datei direkt startet -> zwei Mails an sich selbst
if __name__ == "__main__":
    from mailer import SMTP_USER

    test_mails = [
        {"empfaenger": SMTP_USER, "betreff": "Test 1", "text": "Erste Testmail"},
        {"empfaenger": SMTP_USER, "betreff": "Test 2", "text": "Zweite Testmail"},
    ]
    ergebnis = verschicke_alle(test_mails)

    for mail in ergebnis:
        print(mail["betreff"], "->", mail.get("status", "nicht bearbeitet"))
