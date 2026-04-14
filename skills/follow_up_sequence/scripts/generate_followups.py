# import json
# import re
# from datetime import date, timedelta
# from typing import Dict, Any, List

# from llm.groq_client import chat, clean_json
# from orchestrator.skill_provider import load_skill
# from db.email_sequence_repository import save_sequence


# async def generate_and_save_followups(user_id: str, recipient_info: Dict[str, Any]) -> str:
#     """
#     Generate follow-up emails for a recipient and save them to the database.
    
#     Args:
#         user_id: User ID
#         recipient_info: Dict with keys: who, email, outcome, value_prop, proof, signal
    
#     Returns:
#         Formatted string showing all generated emails for user confirmation
#     """
#     # Load SKILL.md
#     skill_content = load_skill("follow_up_sequence")
    
#     # Prepare recipient context
#     context = {
#         "recipient_name": recipient_info.get("who", "there"),
#         "recipient_email": recipient_info.get("email", ""),
#         "desired_outcome": recipient_info.get("outcome", ""),
#         "value_proposition": recipient_info.get("value_prop", ""),
#         "proof_points": recipient_info.get("proof", ""),
#         "personalization_signal": recipient_info.get("signal", "")
#     }
    
#     # System prompt for LLM
#     system_prompt = f"""
# {skill_content}

# You are generating 3 follow-up emails for a cold email that was just sent.

# Context about the original email:
# - Recipient: {context['recipient_name']}
# - Desired outcome: {context['desired_outcome']}
# - Value proposition: {context['value_proposition']}
# - Proof points: {context['proof_points']}
# - Personalization signal: {context['personalization_signal']}

# Generate 3 follow-up emails following the cadence and guidelines above:
# - Touch 2 (Day 3): Use Proof angle or Social Proof
# - Touch 3 (Day 7): Use Insight angle or Curiosity angle
# - Touch 4 (Day 28): Use Breakup angle

# CRITICAL RULES:
# - NEVER use banned phrases: "Just wanted to follow up", "Circling back", "Bumping this", "Did you get a chance"
# - Use a DIFFERENT angle for each touch
# - Keep each email under 150 words
# - Each email must stand alone (assume they didn't read previous emails)
# - For Touch 4, use the breakup email template provided in the guidelines

# Return ONLY a valid JSON array with this exact structure:
# [
#   {{"touch_number": 2, "subject": "Brief subject line for follow-up 2", "body": "Full email body for touch 2"}},
#   {{"touch_number": 3, "subject": "Brief subject line for follow-up 3", "body": "Full email body for touch 3"}},
#   {{"touch_number": 4, "subject": "Brief subject line for follow-up 4", "body": "Full email body for touch 4"}}
# ]

# Do NOT include any markdown formatting, code blocks, or extra text. Return ONLY the JSON array.
# """
    
#     # Call LLM
#     user_message = f"Generate 3 follow-up emails for {context['recipient_name']} using the provided context."
#     response = await chat(system_prompt, user_message)
    
#     # Clean and parse JSON
#     cleaned = clean_json(response)
    
#     # Try to parse JSON, with regex fallback
#     try:
#         followups = json.loads(cleaned)
#     except json.JSONDecodeError:
#         # Fallback: find JSON array using regex
#         match = re.search(r'\[\s*\{.*?\}\s*\]', cleaned, re.DOTALL)
#         if match:
#             try:
#                 followups = json.loads(match.group())
#             except json.JSONDecodeError:
#                 raise Exception("Failed to parse LLM response as JSON")
#         else:
#             raise Exception("No valid JSON found in LLM response")
    
#     # Validate structure
#     if not isinstance(followups, list) or len(followups) != 3:
#         raise Exception(f"Expected 3 follow-ups, got {len(followups)}")
    
#     # Calculate scheduled dates
#     today = date.today()
#     scheduled_dates = {
#         2: today + timedelta(days=3),
#         3: today + timedelta(days=7),
#         4: today + timedelta(days=28)
#     }
    
#     # Prepare emails for database
#     emails_to_save = []
#     for followup in followups:
#         touch = followup.get("touch_number")
#         if touch not in [2, 3, 4]:
#             raise Exception(f"Invalid touch number: {touch}")
        
#         emails_to_save.append({
#             "touch_number": touch,
#             "scheduled_date": scheduled_dates[touch].isoformat(),
#             "subject": followup.get("subject", f"Re: {context['recipient_name']}"),
#             "body": followup.get("body", "")
#         })
    
#     # Prepare recipient info for DB
#     recipient_info_db = {
#         "name": context["recipient_name"],
#         "outcome": context["desired_outcome"],
#         "value_prop": context["value_proposition"],
#         "proof": context["proof_points"],
#         "signal": context["personalization_signal"]
#     }
    
#     # Save to database
#     saved = save_sequence(
#         user_id=user_id,
#         recipient_email=recipient_info.get("email", ""),
#         recipient_info=recipient_info_db,
#         emails=emails_to_save
#     )
    
#     # Format response for user confirmation
#     formatted_response = f"**Follow-up sequence generated for {context['recipient_name']}**\n\n"
    
#     for followup in followups:
#         touch = followup.get("touch_number")
#         day_map = {2: "Day 3", 3: "Day 7", 4: "Day 28"}
#         formatted_response += f"**Touch {touch} ({day_map[touch]}):**\n"
#         formatted_response += f"Subject: {followup.get('subject', 'No subject')}\n"
#         formatted_response += f"Body: {followup.get('body', 'No body')[:200]}...\n\n"
    
#     formatted_response += f"✅ {len(saved)} follow-up emails saved to database."
#     formatted_response += "\n\nDo you want to save these follow-ups? (yes/no)"
    
#     return formatted_response

# import json
# import os
# import re
# from datetime import date, timedelta
# from typing import Dict, Any, List

# from llm.groq_client import chat, clean_json
# from orchestrator.skill_provider import load_skill
# from db.email_sequence_repository import save_sequence
# from utils.cold_email_helper import load_reference


# def generate_and_save_followups(user_id: str, recipient_info: Dict[str, Any]) -> str:
#     """
#     Generate follow-up emails for a recipient and save them to the database.
    
#     Args:
#         user_id: User ID
#         recipient_info: Dict with keys: who, email, outcome, value_prop, proof, signal
    
#     Returns:
#         Formatted string showing all generated emails for user confirmation
#     """
#     # Load SKILL.md
#     skill_md = load_skill("follow_up_sequence")
    
#     # Load follow-up reference rules
#     followup_rules = load_reference("followupsequence.md")
    
#     # Prepare recipient context
#     context = {
#         "recipient_name": recipient_info.get("who", "there"),
#         "recipient_email": recipient_info.get("email", ""),
#         "desired_outcome": recipient_info.get("outcome", ""),
#         "value_proposition": recipient_info.get("value_prop", ""),
#         "proof_points": recipient_info.get("proof", ""),
#         "personalization_signal": recipient_info.get("signal", "")
#     }
    
#     # System prompt for LLM
#     system_prompt = f"""
# {skill_md}

# ## Follow-Up Reference Rules:
# {followup_rules if followup_rules else "No additional rules provided."}

# ## Recipient Context:
# - Recipient: {context['recipient_name']}
# - Email: {context['recipient_email']}
# - Desired outcome: {context['desired_outcome']}
# - Value proposition: {context['value_proposition']}
# - Proof points: {context['proof_points']}
# - Personalization signal: {context['personalization_signal']}

# Generate Touch 2, 3, 4 emails following the rules above exactly.

# CRITICAL RULES:
# - NEVER use banned phrases: "Just wanted to follow up", "Circling back", "Bumping this", "Did you get a chance"
# - Use a DIFFERENT angle for each touch:
#   * Touch 2: Use Proof angle or Social Proof
#   * Touch 3: Use Insight angle or Curiosity angle
#   * Touch 4: Use Breakup angle
# - Keep each email under 150 words
# - Each email must stand alone (assume they didn't read previous emails)
# - For Touch 4, use the breakup email template

# Return ONLY a valid JSON array with this exact structure:
# [
#   {{"touch_number": 2, "subject": "Brief subject line for follow-up 2", "body": "Full email body for touch 2"}},
#   {{"touch_number": 3, "subject": "Brief subject line for follow-up 3", "body": "Full email body for touch 3"}},
#   {{"touch_number": 4, "subject": "Brief subject line for follow-up 4", "body": "Full email body for touch 4"}}
# ]

# Do NOT include any markdown formatting, code blocks, or extra text. Return ONLY the JSON array.
# """
    
#     # Call LLM
#     user_message = f"Generate 3 follow-up emails for {context['recipient_name']} using the provided context and rules."
#     response = chat(system_prompt, user_message)
    
#     # Clean and parse JSON
#     cleaned = clean_json(response)
    
#     # Try to parse JSON, with regex fallback
#     try:
#         followups = json.loads(cleaned)
#     except json.JSONDecodeError:
#         # Fallback: find JSON array using regex
#         match = re.search(r'\[\s*\{.*?\}\s*\]', cleaned, re.DOTALL)
#         if match:
#             try:
#                 followups = json.loads(match.group())
#             except json.JSONDecodeError:
#                 raise Exception("Failed to parse LLM response as JSON")
#         else:
#             raise Exception("No valid JSON found in LLM response")
    
#     # Validate structure
#     if not isinstance(followups, list) or len(followups) != 3:
#         raise Exception(f"Expected 3 follow-ups, got {len(followups)}")
    
#     # Calculate scheduled dates
#     today = date.today()
#     scheduled_dates = {
#         2: today + timedelta(days=3),
#         3: today + timedelta(days=7),
#         4: today + timedelta(days=28)
#     }
    
#     # Prepare emails for database
#     emails_to_save = []
#     for followup in followups:
#         touch = followup.get("touch_number")
#         if touch not in [2, 3, 4]:
#             raise Exception(f"Invalid touch number: {touch}")
        
#         emails_to_save.append({
#             "touch_number": touch,
#             "scheduled_date": scheduled_dates[touch].isoformat(),
#             "subject": followup.get("subject", f"Re: {context['recipient_name']}"),
#             "body": followup.get("body", "")
#         })
    
#     # Prepare recipient info for DB
#     recipient_info_db = {
#         "name": context["recipient_name"],
#         "outcome": context["desired_outcome"],
#         "value_prop": context["value_proposition"],
#         "proof": context["proof_points"],
#         "signal": context["personalization_signal"]
#     }
    
#     # Save to database
#     saved = save_sequence(
#         user_id=user_id,
#         recipient_email=recipient_info.get("email", ""),
#         recipient_info=recipient_info_db,
#         emails=emails_to_save
#     )
    
#     # Format response for user confirmation
#     formatted_response = f"**Follow-up sequence generated for {context['recipient_name']}**\n\n"
    
#     for followup in followups:
#         touch = followup.get("touch_number")
#         day_map = {2: "Day 3", 3: "Day 7", 4: "Day 28"}
#         formatted_response += f"**Touch {touch} ({day_map[touch]}):**\n"
#         formatted_response += f"Subject: {followup.get('subject', 'No subject')}\n"
#         formatted_response += f"Body: {followup.get('body', 'No body')[:200]}...\n\n"
    
#     formatted_response += f"✅ {len(saved)} follow-up emails saved to database."
#     formatted_response += "\n\nDo you want to save these follow-ups? (yes/no)"
    
#     return formatted_response

import json
import os
import re
from datetime import date, timedelta
from typing import Dict, Any, List, Tuple

from llm.groq_client import chat, clean_json
from orchestrator.skill_provider import load_skill
from db.email_sequence_repository import save_sequence
from utils.cold_email_helper import load_reference


def _generate_emails_from_llm(user_id: str, recipient_info: Dict[str, Any]) -> List[Dict]:
    """Internal — calls LLM and returns parsed followup list. Does NOT save."""
    skill_md = load_skill("follow_up_sequence")
    followup_rules = load_reference("followupsequence.md")

    context = {
        "recipient_name": recipient_info.get("who", "there"),
        "recipient_email": recipient_info.get("email", ""),
        "desired_outcome": recipient_info.get("outcome", ""),
        "value_proposition": recipient_info.get("value_prop", ""),
        "proof_points": recipient_info.get("proof", ""),
        "personalization_signal": recipient_info.get("signal", "")
    }

    system_prompt = f"""
{skill_md}

## Follow-Up Reference Rules:
{followup_rules if followup_rules else "No additional rules provided."}

## Recipient Context:
- Recipient: {context['recipient_name']}
- Email: {context['recipient_email']}
- Desired outcome: {context['desired_outcome']}
- Value proposition: {context['value_proposition']}
- Proof points: {context['proof_points']}
- Personalization signal: {context['personalization_signal']}

Generate Touch 2, 3, 4 emails following the rules above exactly.

CRITICAL RULES:
- NEVER use banned phrases: "Just wanted to follow up", "Circling back", "Bumping this", "Did you get a chance"
- Use a DIFFERENT angle for each touch:
  * Touch 2: Proof angle or Social Proof
  * Touch 3: Insight angle or Curiosity angle
  * Touch 4: Breakup angle
- Keep each email under 150 words
- Each email must stand alone
- Touch 4 must use the breakup email template

Return ONLY a valid JSON array:
[
  {{"touch_number": 2, "subject": "string", "body": "string"}},
  {{"touch_number": 3, "subject": "string", "body": "string"}},
  {{"touch_number": 4, "subject": "string", "body": "string"}}
]
No markdown, no extra text. JSON only.
"""

    user_message = f"Generate 3 follow-up emails for {context['recipient_name']}."
    response = chat(system_prompt, user_message)
    cleaned = clean_json(response)

    try:
        followups = json.loads(cleaned)
    except json.JSONDecodeError:
        match = re.search(r'\[\s*\{.*?\}\s*\]', cleaned, re.DOTALL)
        if match:
            followups = json.loads(match.group())
        else:
            raise Exception("Failed to parse LLM response as JSON")

    if not isinstance(followups, list) or len(followups) != 3:
        raise Exception(f"Expected 3 follow-ups, got {len(followups)}")

    return followups, context


async def generate_followup_previews(user_id: str, recipient_info: Dict[str, Any]) -> Tuple[str, List[Dict]]:
    """
    Generate follow-up emails via LLM and return preview string + raw data.
    Does NOT save to DB.
    """
    followups, context = _generate_emails_from_llm(user_id, recipient_info)

    today = date.today()
    scheduled_dates = {
        2: today + timedelta(days=3),
        3: today + timedelta(days=7),
        4: today + timedelta(days=28)
    }

    # build emails_data for later saving
    emails_data = []
    for followup in followups:
        touch = followup.get("touch_number")
        emails_data.append({
            "touch_number": touch,
            "scheduled_date": scheduled_dates[touch].isoformat(),
            "subject": followup.get("subject", ""),
            "body": followup.get("body", "")
        })

    # build preview string
    day_map = {2: "Day 3", 3: "Day 7", 4: "Day 28"}
    preview = f"**Follow-up sequence for {context['recipient_name']}:**\n\n"
    for followup in followups:
        touch = followup.get("touch_number")
        preview += f"**Touch {touch} ({day_map.get(touch, '')}):**\n"
        preview += f"Subject: {followup.get('subject', '')}\n"
        preview += f"{followup.get('body', '')[:200]}...\n\n"

    return preview, emails_data


def save_followups(user_id: str, recipient_info: Dict[str, Any], emails_data: List[Dict]):
    """
    Save pre-generated follow-up emails to DB.
    Called only after user confirms.
    """
    recipient_info_db = {
        "name": recipient_info.get("who", ""),
        "outcome": recipient_info.get("outcome", ""),
        "value_prop": recipient_info.get("value_prop", ""),
        "proof": recipient_info.get("proof", ""),
        "signal": recipient_info.get("signal", "")
    }

    save_sequence(
        user_id=user_id,
        recipient_email=recipient_info.get("email", ""),
        recipient_info=recipient_info_db,
        emails=emails_data
    )