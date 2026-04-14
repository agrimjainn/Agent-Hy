import os
import re
import json
from skills.cold_email.scripts.send_email import send_cold_email
from llm.groq_client import chat
from db.skill_state_repository import get_state, save_state, clear_state

REFERENCE_DIR = os.path.join(os.path.dirname(__file__), "../references")

def load_reference(filename: str) -> str:
    path = os.path.join(REFERENCE_DIR, filename)
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    return ""

def clean_variant_text(variant_text: str) -> tuple:
    """
    Clean variant text to extract subject and body separately
    Returns (subject, clean_body)
    """
    lines = variant_text.split('\n')
    subject = "Cold Outreach"
    body_lines = []
    
    for line in lines:
        # Check if this is a subject line
        subject_match = re.match(r'(?i)subject\s*:\s*(.+)', line)
        if subject_match:
            subject = subject_match.group(1).strip()
            continue
        
        # Skip empty lines at start
        if not body_lines and not line.strip():
            continue
            
        # Skip quality check lines
        if re.match(r'(?i)quality|check|✓|•|-', line.strip()):
            continue
            
        # Add to body
        body_lines.append(line)
    
    # Clean body - remove any remaining quality check sections
    body = '\n'.join(body_lines).strip()
    
    # Remove any trailing quality check sections that might have been missed
    body = re.sub(r'(?i)quality\s*check:.*$', '', body, flags=re.DOTALL).strip()
    body = re.sub(r'(?i)✓.*$', '', body, flags=re.MULTILINE).strip()
    
    return subject, body

def parse_variants(response: str) -> list:
    """Parse variations from LLM response"""
    # First try to parse JSON if available
    try:
        data = json.loads(response)
        if "variations" in data:
            return [f"Subject: {v['subject']}\n{v['body']}" for v in data["variations"]]
    except:
        pass
    
    # Split by Variation pattern
    variants = re.split(r'(?i)variation\s*[#\-]?\s*\d+', response)
    variants = [v.strip() for v in variants if v.strip()]
    
    # Filter out quality check sections
    cleaned_variants = []
    for v in variants:
        # Check if this is quality check (has quality keywords and no email content)
        if re.match(r'(?i)quality|check|score|✓|•|-', v[:100]) and len(v) < 500:
            continue
        cleaned_variants.append(v)
    
    return cleaned_variants[:3]  # Only return up to 3 variations

def extract_subject(variant_text: str) -> str:
    """Extract subject line from variant"""
    lines = variant_text.split('\n')
    for line in lines:
        if re.match(r'(?i)subject\s*:', line):
            return re.sub(r'(?i)subject\s*:', '', line).strip()
    return "Cold Outreach"

def extract_body(variant_text: str) -> str:
    """Extract clean body from variant without subject line"""
    lines = variant_text.split('\n')
    body_lines = []
    
    for line in lines:
        # Skip subject lines
        if re.match(r'(?i)subject\s*:', line):
            continue
        # Skip quality check lines
        if re.match(r'(?i)quality|check|✓|•|-', line.strip()):
            continue
        body_lines.append(line)
    
    return '\n'.join(body_lines).strip()

def format_variants_for_display(variants: list) -> str:
    """Format variants nicely for display"""
    formatted = []
    for i, variant in enumerate(variants, 1):
        subject = extract_subject(variant)
        body = extract_body(variant)
        
        formatted.append(f"**Variation {i}**")
        formatted.append(f"**Subject:** {subject}")
        formatted.append(f"**Body:**")
        formatted.append(body)
        formatted.append("")  # Empty line between variations
    
    return '\n'.join(formatted)

def clean_quality_check(response: str) -> str:
    """Extract and format quality check section"""
    # Look for quality check section
    lines = response.split('\n')
    quality_lines = []
    in_quality = False
    
    for line in lines:
        if re.match(r'(?i)quality\s*check|5-point\s*quality', line):
            in_quality = True
            quality_lines.append(line)
        elif in_quality and line.strip():
            # Format quality check items
            if re.match(r'[✓✓•\-*]', line.strip()):
                quality_lines.append(line.strip())
            elif line.strip() and not re.match(r'(?i)variation', line):
                quality_lines.append(f"• {line.strip()}")
        elif in_quality and not line.strip():
            continue
        elif in_quality and re.match(r'(?i)variation', line):
            break
    
    if quality_lines:
        return '\n'.join(quality_lines)
    return ""