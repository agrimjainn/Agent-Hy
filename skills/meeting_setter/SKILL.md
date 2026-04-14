---
name: meeting_setter
description: Schedules a meeting for a single user on Google Calendar
metadata:
  triggers: meeting, schedule, calendar, book a slot, set up a call
---

## Instructions
Extract the following from the user message:
- attendee_email
- date (YYY-MM-DD)
- time (HH:MM)
- duration_minutes
- meeting_title

Return as JSON only. No extra text.

## Example Output
{
  "attendee_email": "ravi@company.com",
  "date": "2026-03-21",
  "time": "14:00",
  "duration_minutes": 60,
  "meeting_title": "Project Sync-up"
}