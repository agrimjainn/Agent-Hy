from llm.groq_client import chat
from orchestrator.skill_provider import build_skills_context, list_skills
from db.skill_state_repository import get_state

def classify_intent(message: str,  user_id: str, history: list = []) -> str:
    skills = list_skills()
    if user_id:
        for skill_name in skills:
            state = get_state(user_id, skill_name)
            if state:
                print(f"ACTIVE SKILL FOUND: {skill_name}")
                return skill_name
    print("IGNORED")

    skills_context = build_skills_context()
    
    history_text = "\n".join([
        f"{h['role'].upper()}: {h['message']}"
        for h in history[-6:]  # last 6 messages only
    ]) if history else ""

    SYSTEM_PROMPT = f"""
You are an intent classifier for Agent Hy.
Available skills:
{skills_context}

**Special intent:**
- "general" - Use this for casual conversation, greetings, small talk, or questions that don't require any specific skill

**Classification Rules:**
1. Return "general" if the user is:
   - Greeting (hello, hi, hey, good morning)
   - Asking about you (who are you, what can you do)
   - Having casual conversation
   - Asking general knowledge questions
   - Not requesting any specific action

2. Return a skill name ONLY if the user is explicitly asking to:
   - Create or manage something (ticket, meeting, email, etc.)
   - Perform a specific task that matches a skill

3. Return "cold_email" if user wants to write a cold email
4. Return "meeting_skill" if meeting request involves 1 person only
5. Return "meeting_swarm" if meeting request involves 2 or more people

Recent conversation:
{history_text}

Return ONLY the skill folder name. Nothing else.
"""
    intent = chat(SYSTEM_PROMPT, message)
    return intent.strip().lower()