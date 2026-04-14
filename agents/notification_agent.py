import base64
from agents.base_agents import BaseAgent
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from email.mime.text import MIMEText

class NotificationAgent(BaseAgent):
    async def run(self, input: dict) -> dict:
        attendees = input.get("attendees", [])
        slot = input.get("confirmed_slot")
        title = input.get("title", "Meeting")

        creds = Credentials.from_authorized_user_file("token.json")
        service = build("gmail", "v1", credentials=creds)

        for email in attendees:
            msg = MIMEText(f"You have been invited to: {title} at {slot}")
            msg["to"]= email
            msg["subject"] = f"Meeting Invite: {title}"
            raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
            service.users().messages().send(
                userId = "me", body={"raw": raw}
            ).execute()

        return {"notified": attendees, "slots": slot}