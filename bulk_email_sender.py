"""
Bulk Email Sender from CSV
---------------------------
Sends personalized emails to a list of recipients stored in a CSV file.

SETUP:
1. Install dependencies (only standard library is used, so nothing extra needed).
2. Create a CSV file named 'contacts.csv' with at least these columns:
   name,email
   e.g.:
   John Doe,john@example.com
   Jane Smith,jane@example.com

   You can add more columns (e.g. company) and use them in the template.

3. Fill in your SMTP credentials below (see notes for Gmail/Outlook).

4. Run: python bulk_email_sender.py
"""

import csv
import smtplib
import time
import sys
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

# ------------------- CONFIGURATION -------------------

SMTP_SERVER = "smtp.gmail.com"      # smtp.gmail.com | smtp.office365.com | smtp-mail.outlook.com etc.
SMTP_PORT = 587                     # 587 for TLS, 465 for SSL

SENDER_EMAIL = "your_email@gmail.com"
SENDER_PASSWORD = "your_app_password"   # Use an App Password, NOT your normal password (see notes below)

CSV_FILE = "contacts.csv"           # CSV must have at least 'name' and 'email' columns

SUBJECT_TEMPLATE = "Hello {name}, check this out!"
BODY_TEMPLATE = """\
Hi {name},

This is a personalized email sent just for you.

Best regards,
Your Name
"""

DELAY_BETWEEN_EMAILS = 2            # seconds, to avoid hitting rate limits / being flagged as spam

# -------------------------------------------------------


def read_contacts(csv_file):
    """Read contacts from CSV file. Returns a list of dicts."""
    contacts = []
    try:
        with open(csv_file, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row.get("email"):
                    contacts.append(row)
    except FileNotFoundError:
        print(f"Error: '{csv_file}' not found.")
        sys.exit(1)
    return contacts


def build_message(sender_email, recipient_email, subject, body):
    """Build a MIME email message."""
    msg = MIMEMultipart()
    msg["From"] = sender_email
    msg["To"] = recipient_email
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain"))
    return msg


def send_bulk_emails():
    contacts = read_contacts(CSV_FILE)

    if not contacts:
        print("No valid contacts found in CSV. Exiting.")
        return

    print(f"Found {len(contacts)} contacts. Connecting to SMTP server...")

    try:
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
    except smtplib.SMTPAuthenticationError:
        print("Authentication failed. Check your email/app password.")
        return
    except Exception as e:
        print(f"Could not connect to SMTP server: {e}")
        return

    sent_count = 0
    failed = []

    for contact in contacts:
        name = contact.get("name", "there")
        email = contact["email"]

        try:
            subject = SUBJECT_TEMPLATE.format(**contact)
            body = BODY_TEMPLATE.format(**contact)
        except KeyError as e:
            print(f"Skipping {email}: missing column {e} used in template.")
            failed.append(email)
            continue

        msg = build_message(SENDER_EMAIL, email, subject, body)

        try:
            server.sendmail(SENDER_EMAIL, email, msg.as_string())
            print(f"✔ Sent to {name} <{email}>")
            sent_count += 1
        except Exception as e:
            print(f"✘ Failed to send to {email}: {e}")
            failed.append(email)

        time.sleep(DELAY_BETWEEN_EMAILS)

    server.quit()

    print("\n--- Summary ---")
    print(f"Total contacts: {len(contacts)}")
    print(f"Successfully sent: {sent_count}")
    print(f"Failed: {len(failed)}")
    if failed:
        print("Failed addresses:", ", ".join(failed))


if __name__ == "__main__":
    send_bulk_emails()
