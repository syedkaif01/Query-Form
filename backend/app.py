from flask import Flask, request, jsonify
from flask_cors import CORS
import smtplib, os
from email.mime.text import MIMEText
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)
CORS(app)

# Read from .env
SMTP_HOST = os.getenv("SMTP_HOST")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER")
SMTP_PASS = os.getenv("SMTP_PASS")
TO_EMAIL = os.getenv("TO_EMAIL")
USE_TLS = os.getenv("USE_TLS", "true").lower() == "true"

@app.route('/api/query', methods=['POST'])
def send_query():
    try:
        data = request.get_json(force=True)
        name = data.get('name', '').strip()
        email = data.get('email', '').strip()
        phone = data.get('phone', '').strip()
        subject = data.get('subject', '').strip()
        message = data.get('message', '').strip()

        if not name or not email or not subject or not message:
            return jsonify({"error": "Missing required fields"}), 400

        # Build email body
        body = f"""
        New query received:

        Name: {name}
        Email: {email}
        Phone: {phone}
        Subject: {subject}

        Message:
        {message}
        """

        msg = MIMEText(body, _charset="utf-8")
        msg['Subject'] = f"New Query: {subject}"
        msg['From'] = SMTP_USER
        msg['To'] = TO_EMAIL

        # Send email via SMTP
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=20) as server:
            server.ehlo()
            if USE_TLS:
                server.starttls()
                server.ehlo()
            server.login(SMTP_USER, SMTP_PASS)
            server.sendmail(SMTP_USER, [TO_EMAIL], msg.as_string())

        return jsonify({"success": True}), 200

    except Exception as e:
        print("Email error:", repr(e))
        return jsonify({"error": "Email send failed"}), 500

if __name__ == '__main__':
    app.run(debug=True)

