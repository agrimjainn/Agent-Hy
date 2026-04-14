import json
from integrations.google_calendar import create_calendar_event
from llm.groq_client import chat, clean_json

async def schedule_meeting(message: str, skill_md: str, user_id: str) -> str:
    extracted = chat(skill_md, message)
    print("LLM RAW OUTPUT:", extracted)

    cleaned = clean_json(extracted)

    try:
        data = json.loads(cleaned)
    except json.JSONDecodeError:
        return f"Could not extract meeting details. LLM said: {extracted}"

    result = create_calendar_event(
        title=data.get("meeting_title", "Meeting"),
        attendee=data.get("attendee_email"),
        date=data.get("date"),
        time=data.get("time"),
        duration=data.get("duration_minutes", 30),
        user_id=user_id
    )

    return f"Meeting scheduled: {result}"