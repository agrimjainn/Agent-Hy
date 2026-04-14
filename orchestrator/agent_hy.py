from orchestrator.intent_classifier import classify_intent
from orchestrator.skill_provider import load_skill
from skills.jira_ticket.scripts.create_ticket import create_ticket
from skills.meeting_setter.scripts.schedule_meeting import schedule_meeting
from skills.legal_clause_interpreter.scripts.segment_clause import interpret_legal
from skills.cold_email.scripts.write_email import write_cold_email
from swarm.meeting_swarm import run_meeting_swarm
from llm.groq_client import chat
from db.conversation_repository import get_conversation_history

class AgentHy:
    async def handle(self, message: str, user_id: str) -> str:
        # load history first
        history = get_conversation_history(user_id, limit=20)

        # pass history to classifier so it knows ongoing context
        intent = classify_intent(message, user_id ,history)
        print("INTENT:", intent)

        if intent == "jira_ticket":
            skill_md = load_skill("jira_ticket")
            return await create_ticket(message, skill_md, user_id)

        elif intent == "meeting_setter":
            skill_md = load_skill("meeting_setter")
            return await schedule_meeting(message, skill_md, user_id)

        elif intent == "meeting_swarm":
            return await run_meeting_swarm(message, user_id)

        elif intent == "legal_clause_interpreter":
            skill_md = load_skill("legal_clause_interpreter")
            return await interpret_legal(message, skill_md, user_id)

        elif intent == "cold_email":
            skill_md = load_skill("cold_email")
            return await write_cold_email(message, skill_md, user_id)

        else:
            return chat("You are Agent Hy, a helpful work assistant.", message)