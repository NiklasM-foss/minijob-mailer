import os
import smtplib
from email.message import EmailMessage

from dotenv import load_dotenv

# Zugangsdaten aus .env
load_dotenv()
SMTP_HOST = "smtp.gmail.com"
SMTP_PORT = 465
SMTP_USER = os.getenv("SMTP_USER")
SMTP_PASS = os.getenv("SMTP_PASS")


def sende_mail(empfaenger, betreff, text):
    """Schickt eine Mail über das eigene Gmail-Konto."""
    msg = EmailMessage()
    msg["From"] = SMTP_USER
    msg["To"] = empfaenger
    msg["Subject"] = betreff
    msg.set_content(text)

    with smtplib.SMTP_SSL(SMTP_HOST, SMTP_PORT) as server:
        server.login(SMTP_USER, SMTP_PASS)
        server.send_message(msg)


# Test: nur wenn man diese Datei direkt startet -> Mail an sich selbst
if __name__ == "__main__":
    sende_mail(SMTP_USER, "Test", "Hallo, das ist ein Test aus mailer.py")
    print("Gesendet")
