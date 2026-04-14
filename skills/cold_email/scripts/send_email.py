import base64
import os
from email.mime.text import MIMEText
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from db.user_repository import get_google_token

def send_cold_email(to_email: str, subject: str, body: str, user_id: str) -> str:
    try:
        token_data = get_google_token(user_id)
        if not token_data:
            return "No Google token found. Please login again."

        creds = Credentials(
            token=token_data["token"],
            refresh_token=token_data["refresh_token"],
            token_uri=token_data["token_uri"],
            client_id=token_data["client_id"],
            client_secret=token_data["client_secret"],
            scopes=token_data["scopes"]
        )

        service = build("gmail", "v1", credentials=creds)

        msg = MIMEText(body, "plain")
        msg["To"] = to_email
        msg["Subject"] = subject

        raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
        service.users().messages().send(
            userId="me",
            body={"raw": raw}
        ).execute()

        return f"Email sent successfully to {to_email}"

    except Exception as e:
        return f"Failed to send email: {str(e)}"