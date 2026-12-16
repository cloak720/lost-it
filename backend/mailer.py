"""Send emails with Python's built-in smtplib.

If SMTP settings are not filled in (.env), Lost-It runs in DEV MODE:
the email is printed in the backend terminal instead of being sent.
"""
import smtplib
import ssl
from email.message import EmailMessage

from config import Config


def mail_configured():
    return bool(Config.SMTP_HOST and Config.SMTP_USER and Config.SMTP_PASSWORD)


def send_email(to, subject, text):
    if not mail_configured():
        line = "=" * 60
        print(f"\n{line}\n[DEV MODE] Email not really sent (SMTP not set up)\n"
              f"To: {to}\nSubject: {subject}\n\n{text}\n{line}\n", flush=True)
        return

    msg = EmailMessage()
    msg["From"] = f"Lost-It <{Config.MAIL_FROM}>"
    msg["To"] = to
    msg["Subject"] = subject
    msg.set_content(text)

    with smtplib.SMTP(Config.SMTP_HOST, Config.SMTP_PORT, timeout=15) as server:
        server.starttls(context=ssl.create_default_context())
        server.login(Config.SMTP_USER, Config.SMTP_PASSWORD)
        server.send_message(msg)
