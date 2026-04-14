---
name: legal_clause_interpreter
description: Interprets legal documents, flags risks, extracts obligations and deadlines
metadata:
  triggers: contract, NDA, legal, clause, agreement, MOU, SLA, terms, review document
---

## Purpose
Interprets legal documents by:
1. Explaining clauses in plain English
2. Flagging risky or unusual clauses
3. Extracting key obligations and deadlines

## Trigger Conditions
Route to this skill when user message contains:
- Legal document, contract, agreement, clause, NDA, MOU, SLA, terms
- "explain this contract", "what does this mean", "review this document"
- File upload of PDF or raw pasted legal text

## Function Signature
```python
async def interpret_legal(message: str, skill_md: str, user_id: str) -> str
```

## Input Sources
- **PDF upload**: extracted text passed via `message` with `[File: filename.pdf]` prefix
- **Raw text paste**: user pastes contract text directly in message

## Output Format
Return both:
1. Plain English summary per clause
2. Structured JSON with clause analysis

## JSON Schema
```json
{
  "document_summary": "string",
  "clauses": [
    {
      "clause_id": "C1",
      "title": "string",
      "original_text": "string",
      "plain_english": "string",
      "risk_level": "low | medium | high | critical",
      "risk_reason": "string | null",
      "obligations": ["string"],
      "deadlines": ["string"]
    }
  ],
  "overall_risk": "low | medium | high | critical",
  "key_obligations_summary": ["string"],
  "key_deadlines_summary": ["string"]
}
```

## Risk Level Definitions
- **low**: Standard boilerplate, no unusual terms
- **medium**: Non-standard but common; worth reviewing
- **high**: Potentially unfavorable; consult a lawyer
- **critical**: Severely one-sided, illegal, or missing key protections

## Instructions
You are a legal document interpreter. Given the legal text in the user message:
1. Split into individual clauses
2. For each clause produce plain English explanation
3. Assess risk level using definitions above
4. Extract all obligations and deadlines
5. Return ONLY valid JSON matching the schema above. No extra text.

## Notes
- Always append disclaimer: "This is not legal advice. Consult a qualified lawyer."
- Use `clean_json()` from groq_client before `json.loads()`
- Inject today's date for deadline resolution: `from datetime import date; today = date.today().isoformat()`
- Max clause length for LLM: 2000 chars per chunk — split document if longer
- If file uploaded, strip `[File: filename.pdf]` prefix before processing