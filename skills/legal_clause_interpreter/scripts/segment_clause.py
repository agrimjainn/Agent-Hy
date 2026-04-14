import json 
import re
from datetime import date
from llm.groq_client import chat, clean_json

DISCLAIMER = "\n\n⚠️ This is not legal advice. Consult a qualified lawyer."

def extract_text_from_message(message: str) ->str:
    if message.startswith("[File:"):
        lines = message.split("\n")
        return "\n".join(lines[1:]).strip()  # Skip the first line which contains the file name
    return message.strip()

def chunk_text(text: str, max_chars: int = 2000) -> list:
    chunks = []
    while len(text) > max_chars:
        split_at = text.rfind("\n", 0, max_chars)
        if split_at == -1:
            split_at = max_chars
        chunks.append(text[:split_at].strip())
        text = text[split_at:].strip()
    if text:
        chunks.append(text)
    return chunks

async def interpret_legal(message: str, skill_md: str, user_id: str) -> str:
    today = date.today().isoformat()
    raw_text = extract_text_from_message(message)

    if not raw_text.strip():
        return "No legal text found. PLease paste a contract or upload a PDF."
    
    chunks = chunk_text(raw_text, max_chars=2000)
    all_clauses = []
    document_summary = ""
    overall_risk = "low"
    key_obligations = []
    key_deadlines = []

    risk_order = ['low', 'medium', 'high', 'critical']
    for i, chunk in enumerate(chunks):
        prompt = f"""{skill_md}

 Today's date is {today}.

Analyze this legal text chunk ({i+1} of {len(chunks)}):

{chunk}

Return ONLY valid JSON. No explanation. No markdown."""
        
        raw = chat(prompt, chunk)
        print(f"LEGAL LLM RAW (chunk {i+1}): {raw}")

        try:
            data = json.loads(clean_json(raw))
        except json.JSONDecodeError:
            match = re.search(r'\{.*\}', raw, re.DOTALL)
            if match:
                try: 
                    data = json.loads(match.group())
                except:
                    continue
            else:
                continue
        
        if i == 0:
            document_summary = data.get("document_summary", "")

        all_clauses.extend(data.get("clauses", []))
        key_obligations.extend(data.get("key_obligations_summary", []))
        key_deadlines.extend(data.get("key_deadlines_summmary", []))

        chunk_risk = data.get("overall_risk", "low")
        if risk_order.index(chunk_risk) > risk_order.index(overall_risk):
            overall_risk = chunk_risk

    if not all_clauses:
        return "Could not interpret the legal document. Please check the content and try again." + DISCLAIMER
        
    response_lines = [
          f"## 📄 Document Summary\n{document_summary}",
          f"\n## ⚠️ Overall Risk: `{overall_risk.upper()}`",
            "\n## 📋 Clause Analysis"
        ]
    
    for clause in all_clauses:
        risk_emoji = {"low": "🟢", "medium": "🟡", "high": "🔴", "critical": "🚨"}.get(clause.get("risk_level", "low"), "🟢")
        response_lines.append(f"""
### {clause.get('clause_id', '')} — {clause.get('title', '')} {risk_emoji}
**Plain English:** {clause.get('plain_english', '')}
**Risk:** {clause.get('risk_level', '').upper()} — {clause.get('risk_reason') or 'Standard clause'}
**Obligations:** {', '.join(clause.get('obligations', [])) or 'None'}
**Deadlines:** {', '.join(clause.get('deadlines', [])) or 'None'}
""")

    if key_obligations:
        response_lines.append("\n## ✅ Key Obligations\n" + "\n".join(f"- {o}" for o in key_obligations))

    if key_deadlines:
        response_lines.append("\n## ⏰ Key Deadlines\n" + "\n".join(f"- {d}" for d in key_deadlines))

    return "\n".join(response_lines) + DISCLAIMER        