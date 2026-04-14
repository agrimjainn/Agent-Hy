from groq import Groq
import os
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))
# llama-3.3-70b-versatile
def chat(system_prompt: str, user_message: str, model: str = "llama-3.3-70b-versatile") -> str:
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message}
        ]
    )
    raw = response.choices[0].message.content
    print("LLM RAW:", raw)  # debug
    return raw


def clean_json(raw: str) -> str:
    """Strip markdown code fences if LLM wraps response in ```json ... ```"""
    cleaned = raw.strip()
    if cleaned.startswith("```"):
        lines = cleaned.split("\n")
        lines = [l for l in lines if not l.strip().startswith("```")]
        cleaned = "\n".join(lines).strip()
    return cleaned