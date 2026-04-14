import json
from typing import TypedDict
from datetime import date
from langgraph.graph import StateGraph, END
from agents.availability_agent import AvailabilityAgent
from agents.scheduler_agent import SchedulerAgent
from agents.notification_agent import NotificationAgent
from llm.groq_client import chat, clean_json

# SHARED STATE
class MeetingState(TypedDict):
    message: str
    attendees: list
    date: str
    title: str
    busy_slots: list
    confirmed_slots: str | None
    status: str
    final_response: str

# NODES
# TODO: Currently on email basis,  later we can extract the emails from the teams app?

async def extract_node(state: MeetingState) -> MeetingState:
    today = date.today().isoformat()
    PROMPT = f"""Today's date is {today}.
Extract from message:
- attendees (list of emails)
- date (YYYY-MM-DD format, resolve relative dates like 'tomorrow' using today's date)
- title

Return a single JSON object only. No explanation. No markdown. Example:
{{"attendees": ["email@example.com"], "date": "2026-03-24", "title": "Meeting"}}"""

    extracted = chat(PROMPT, state["message"])
    print("EXTRACT RAW:", extracted)

    from llm.groq_client import clean_json
    try:
        data = json.loads(clean_json(extracted))
    except json.JSONDecodeError:
        # try to find first valid JSON block
        import re
        match = re.search(r'\{.*?\}', extracted, re.DOTALL)
        if match:
            data = json.loads(match.group())
        else:
            data = {}

    return {
        **state,
        "attendees": data.get("attendees", []),
        "date": data.get("date", today),
        "title": data.get("title", "Team Meeting"),
        "busy_slots": {},
        "confirmed_slot": None,
        "status": "",
        "final_response": ""
    }

async def availability_node(state: MeetingState) -> MeetingState:
    agent = AvailabilityAgent()
    result =  await agent.run({
        "attendees": state["attendees"],
        "date": state["date"]
    })
    return {**state, "busy_slots":  result["busy_slots"]}

async def scheduler_node(state: MeetingState) -> MeetingState:
    agent = SchedulerAgent()
    result = await agent.run({
        "busy_slots": state["busy_slots"],
        "date": state["date"]
    })
    return {
        **state,
        "confirmed_slots": result.get("confirmed_slots"),
        "status": result["status"]
    }

async def notification_node(state: MeetingState) -> MeetingState:
    agent = NotificationAgent()
    await agent.run({
        "attendees": state["attendees"],
        "confirmed_slot": state["confirmed_slot"],
        "title": state["title"]       
    })
    return {
        **state,
        "final_response":f"Meeting '{state['title']}' scheduled on {state['confirmed_slot']} and invites sent to attendees."
    }

def no_slot_node(state: MeetingState) -> MeetingState:
    return {
        **state,
        "final_response": "No available slots for the requested date."
    }

# CONDITIONAL EDGE
def check_slot(state: MeetingState) -> str:
    if state.get("confirmed_slot") and state.get("status") == "found":
        return "notify"
    return "no_slot"

# BUILD GRAPH
def build_meeting_graph() -> StateGraph:
    graph = StateGraph(MeetingState)

    graph.add_node("extract", extract_node)
    graph.add_node("availability", availability_node)
    graph.add_node("scheduler", scheduler_node)
    graph.add_node("notify", notification_node)
    graph.add_node("no_slot", no_slot_node)

    graph.set_entry_point("extract")
    graph.add_edge("extract", "availability")
    graph.add_edge("availability", "scheduler")
    graph.add_conditional_edges("scheduler", check_slot, {
        "notify": "notify",
        "no_slot": "no_slot"
    })
    graph.add_edge("notify", END)
    graph.add_edge("no_slot", END)

    return graph.compile()

# ENTRY POINT
# async def run_meeting_swarm(message: str) -> str:
async def run_meeting_swarm(message: str, user_id: str) -> str:
    graph = build_meeting_graph()
    result = await graph.ainvoke({"message": message, "user_id": user_id})
    return result["final_response"]
