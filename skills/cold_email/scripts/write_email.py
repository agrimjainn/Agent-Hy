import os
import re
import json
from skills.cold_email.scripts.send_email import send_cold_email
from llm.groq_client import chat
from db.skill_state_repository import get_state, save_state, clear_state
from utils.cold_email_helper import clean_quality_check, extract_body, extract_subject, format_variants_for_display, load_reference, parse_variants

NURTURE_KEYWORDS = ["drip", "nurture", "lifecycle", "onboarding sequence", "existing leads", "whitepaper download"]
QUESTIONS = [
    ("who",        "Who is the recipient? (job title, seniority, industry, company size)\nYou can type this or upload a file."),
    ("email",      "What is the recipient's email address?"),
    ("outcome",    "What is the desired outcome? (e.g. book a 15-min call, get a reply)"),
    ("value_prop", "What is your value proposition? (what problem you solve, ROI)\nYou can type or upload your product brief."),
    ("proof",      "Any proof points? (customer names, metrics, case studies)\nYou can type or upload a file."),
    ("signal",     "Any personalization signals? (news, job posts, LinkedIn activity)\nType 'skip' if none."),
]
TOTAL = len(QUESTIONS)

async def write_cold_email(message: str, skill_md: str, user_id: str) -> str:
    if any(kw in message.lower() for kw in NURTURE_KEYWORDS):
        return (
            "This looks like a nurture or lifecycle sequence — not cold outreach. "
            "I'll defer to the `email-sequence` skill for that. Want me to hand it off?"
        )

    state = get_state(user_id, "cold_email")
    print("CURRENT STATE:", state)

    if state.get("stage") == "ask_followup":
        if message.strip().lower() in ["yes", "y"]:
            from skills.follow_up_sequence.scripts.generate_followups import generate_followup_previews
            recipient_info = state.get("recipient_info", {})
            previews, emails_data = await generate_followup_previews(user_id, recipient_info)
            state["pending_followups"] = emails_data
            state["stage"] = "confirm_followup_save"
            save_state(user_id, "cold_email", state)
            return f"{previews}\n\n---\nConfirm to schedule and save these follow-ups? (yes/no)"
        else:
            clear_state(user_id, "cold_email")
            return "No follow-up sequence set up. All done!"

    if state.get("stage") == "confirm_followup_save":
        if message.strip().lower() in ["yes", "y"]:
            from skills.follow_up_sequence.scripts.generate_followups import save_followups
            recipient_info = state.get("recipient_info", {})
            emails_data = state.get("pending_followups", [])
            save_followups(user_id, recipient_info, emails_data)
            clear_state(user_id, "cold_email")
            return "✅ Follow-up sequence saved! Emails will be sent automatically on scheduled dates."
        else:
            clear_state(user_id, "cold_email")
            return "Follow-ups cancelled. All done!"

    # CONFIRM AND SEND STAGE
    if state.get("stage") == "confirm_send":
        if message.strip().lower() in ["yes", "y", "confirm", "send"]:
            variant_text = state.get("selected_variant", "")
            # Clean the variant properly
            subject = extract_subject(variant_text)
            body = extract_body(variant_text)
            to_email = state.get("email", "")

            # Send the email
            result = send_cold_email(to_email, subject, body, user_id)
            
            # Save recipient_info for follow-up
            recipient_info = {
                "who": state.get("who", ""),
                "email": state.get("email", ""),
                "outcome": state.get("outcome", ""),
                "value_prop": state.get("value_prop", ""),
                "proof": state.get("proof", ""),
                "signal": state.get("signal", "")
            }
            
            # Update state to ask for follow-up (do NOT clear yet)
            state["stage"] = "ask_followup"
            state["recipient_info"] = recipient_info
            save_state(user_id, "cold_email", state)
            
            return f"✅ {result}\n\nWould you like me to set up a follow-up sequence for this email? (Touch 2 on Day 3, Touch 3 on Day 7, Touch 4 on Day 28)\nReply yes or no."
        
        elif message.strip().lower() in ["no", "n", "cancel"]:
            state["stage"] = "select_variant"
            save_state(user_id, "cold_email", state)
            variants = state.get("variants", [])
            return f"No problem. Which variant would you like to send instead? (Reply with 1 to {len(variants)})"

        else:
            return "Please reply **yes** to send or **no** to cancel."
        
    # VARIANT SELECT STAGE
    if state.get("stage") == "select_variant":
        variants = state.get("variants", [])
        try:
            choice = int(message.strip()) - 1
            if choice < 0 or choice >= len(variants):
                return f"Please choose a number between 1 and {len(variants)}."
            
            selected = variants[choice]
            # Clean the selected variant
            subject = extract_subject(selected)
            body = extract_body(selected)
            
            # Store the CLEAN version, not the raw variant
            clean_variant = f"Subject: {subject}\n{body}"
            state["selected_variant"] = clean_variant
            state["stage"] = "confirm_send"
            save_state(user_id, "cold_email", state)
            
            return (
                f"📧 **You selected Variation {choice + 1}**\n\n"
                f"**Subject:** {subject}\n\n"
                f"**Body:**\n{body}\n\n"
                f"---\n"
                f"Send this to **{state.get('email')}**?\n"
                f"Reply **yes** to send or **no** to cancel."
            )
        except ValueError:
            return f"Please reply with a number (1 to {len(variants)})."

    # BRAND NEW SESSION
    if not state:
        new_state = {"pending": "who"}
        save_state(user_id, "cold_email", new_state)
        return f"📧 Let's craft your cold email! I'll need a few details.\n\n**Question 1 of {TOTAL}:**\n{QUESTIONS[0][1]}"

    # SAVE ANSWER TO PENDING QUESTION
    pending_key = state.get("pending")

    if pending_key:
        state[pending_key] = message if message.lower() != "skip" else "Not provided"
        state.pop("pending")  # clear pending flag

        # find next unanswered question
        answered_keys = [k for k, _ in QUESTIONS if k in state]
        next_q = None
        for i, (key, question) in enumerate(QUESTIONS):
            if key not in state:
                next_q = (i, key, question)
                break

        if next_q:
            i, key, question = next_q
            state["pending"] = key  # set next pending
            save_state(user_id, "cold_email", state)
            return f"**Question {i + 1} of {TOTAL}:**\n{question}"

        # no more questions — save and generate
        save_state(user_id, "cold_email", state)

    # ALL ANSWERS COLLECTED — GENERATE EMAIL
    print("ALL ANSWERS COLLECTED — GENERATING EMAIL")

    frameworks      = load_reference("frameworks.md")
    personalization = load_reference("personalization.md")
    subject_lines   = load_reference("subject_lines.md")
    benchmark       = load_reference("benchmarks.md")
    follow_up       = load_reference("follow_up_sequence.md")

    system_prompt = f"""You are a world-class B2B cold email copywriter.

STEP 1 — Only after ALL inputs collected:
- Select framework from references based on prospect type
- Explain which framework and why

STEP 2 — Write 2-3 email variations using selected framework

STEP 3 — Run 5-point quality check:
1. Subject line under 5 words, professional capitalization
2. Email under 150 words
3. Single CTA only
4. Personalization passes So What test
5. No buzzwords or exclamation marks

STEP 4 — Output formatted emails with subject lines

## Frameworks:
{frameworks}

## Personalization:
{personalization}

## Subject Line Rules:
{subject_lines}

## Benchmarks:
{benchmark}

## Follow-up Sequences:
{follow_up}

{skill_md}

CRITICAL INSTRUCTION: You MUST follow the exact formatting rules below. No exceptions."""

    user_context = f"""Write exactly 3 cold email variations using this information:

- Recipient: {state.get('who', 'N/A')}
- Email: {state.get('email', 'N/A')}
- Desired outcome: {state.get('outcome', 'N/A')}
- Value proposition: {state.get('value_prop', 'N/A')}
- Proof points: {state.get('proof', 'N/A')}
- Research signal: {state.get('signal', 'N/A')}

================================================================================
FORMATTING RULES (MUST FOLLOW EXACTLY):
================================================================================

For EACH variation, use this EXACT format with line breaks:

Variation 1
Subject: [Your Subject Line Here with Title Case]
[Your email body here with proper sentence case. Start with a capital letter, use proper punctuation, and maintain professional formatting.]

Variation 2
Subject: [Your Subject Line Here with Title Case]
[Your email body here with proper sentence case. Start with a capital letter, use proper punctuation, and maintain professional formatting.]

Variation 3
Subject: [Your Subject Line Here with Title Case]
[Your email body here with proper sentence case. Start with a capital letter, use proper punctuation, and maintain professional formatting.]

CRITICAL FORMATTING RULES:
- Subject line: Use title case (capitalize first letter of each major word)
- Email body: Use sentence case (capitalize first word of each sentence)
- Use proper punctuation throughout
- NEVER write in all lowercase
- NEVER write in all uppercase
- Keep subject lines under 5 words
- Add a BLANK LINE between variations
- DO NOT include quality check in the variations themselves

================================================================================
After the 3 variations, add a SEPARATE section for quality check:

Quality Check:
✓ First point
✓ Second point
✓ Third point
✓ Fourth point
✓ Fifth point

FAILURE TO FOLLOW THIS EXACT FORMAT WILL CAUSE EMAIL DELIVERY FAILURE.
================================================================================

Now write the 3 variations using the EXACT format above:"""

    response = chat(system_prompt, user_context)
    print("EMAIL GEN RAW:", response)

    # Parse variants
    variants = parse_variants(response)

    if not variants:
        clear_state(user_id, "cold_email")
        # Return cleaned raw response if parsing fails
        cleaned_response = re.sub(r'variation\s*\d+', '', response, flags=re.IGNORECASE)
        return f"Here's your cold email:\n\n{cleaned_response.strip()}\n\n(Please copy and send manually)"

    # Store CLEAN variants (without quality check)
    clean_variants = []
    for variant in variants:
        # Clean each variant before storing
        subject = extract_subject(variant)
        body = extract_body(variant)
        clean_variant = f"Subject: {subject}\n{body}"
        clean_variants.append(clean_variant)
    
    state["variants"] = clean_variants
    state["stage"] = "select_variant"
    save_state(user_id, "cold_email", state)

    # Format everything nicely for display
    formatted_variants = format_variants_for_display(clean_variants)
    quality_check = clean_quality_check(response)
    
    output = f"📧 **Here are 3 cold email variations:**\n\n{formatted_variants}"
    
    if quality_check:
        output += f"\n\n---\n\n**Quality Check:**\n{quality_check}"
    
    output += f"\n\n---\n\n**Which variation would you like to send?**\nReply with **1**, **2**, or **3**."
    
    return output