import os
import datetime
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from db.user_repository import get_google_token

def get_calendar_service(user_id: str):
    token_data = get_google_token(user_id)
    if not token_data:
        raise Exception("No Google token found for user. Please login again.")
    creds = Credentials(
        token=token_data["token"],
        refresh_token=token_data["refresh_token"],
        token_uri=token_data["token_uri"],
        client_id=token_data["client_id"],
        client_secret=token_data["client_secret"],
        scopes=token_data["scopes"]
    )
    return build("calendar", "v3", credentials=creds)

def get_free_slots(email: str, date: str, user_id: str) -> list:
    service = get_calendar_service(user_id)
    start = f"{date}T00:00:00Z"
    end = f"{date}T23:59:59Z"
    body = {
        "timeMin": start,
        "timeMax": end,
        "items": [{"id": email}]
    }
    result = service.freebusy().query(body=body).execute()
    return result["calendars"][email]["busy"]

def create_calendar_event(title: str, attendee: str, date: str, time: str, duration: int, user_id: str) -> str:
    service = get_calendar_service(user_id)
    start_dt = f"{date}T{time}:00"
    end_dt = (
        datetime.datetime.fromisoformat(start_dt) +
        datetime.timedelta(minutes=duration)
    ).isoformat()

    event = {
        "summary": title,
        "attendees": [{"email": attendee}],
        "start": {"dateTime": start_dt, "timeZone": "Asia/Kolkata"},
        "end": {"dateTime": end_dt, "timeZone": "Asia/Kolkata"},
    }

    created = service.events().insert(
        calendarId="primary",
        body=event,
        sendUpdates="all"
    ).execute()
    return created.get("htmlLink")