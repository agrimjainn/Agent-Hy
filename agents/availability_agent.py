from agents.base_agents import BaseAgent
from integrations.google_calendar import get_free_slots

class AvailabilityAgent(BaseAgent):
    async def run(self, input: dict) -> dict:
        attendees = input.get("attendees", [])
        date = input.get("date")
        busy_slots = {}

        for email in attendees:
            busy_slots[email] = get_free_slots(email, date)

        return {"busy_slots": busy_slots, "date": date}