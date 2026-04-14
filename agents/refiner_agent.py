from llm.groq_client import chat
from orchestrator.skill_provider import load_skill

async def refine_input(message: str) -> str:
    skill_md = load_skill("refiner")
    refined = chat(skill_md, message)
    return refined.strip()