from datetime import date
from typing import List, Dict, Any
from db.supabase_client import get_supabase


def save_sequence(user_id: str, recipient_email: str, recipient_info: Dict[str, Any], emails: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    supabase = get_supabase()
    
    rows_to_insert = []
    for email in emails:
        rows_to_insert.append({
            "user_id": user_id,
            "recipient_email": recipient_email,
            "recipient_info": recipient_info,
            "touch_number": email["touch_number"],
            "scheduled_date": email["scheduled_date"],
            "sent_date": None,
            "status": "pending",
            "email_subject": email["subject"],
            "email_body": email["body"]
        })
    
    result = supabase.table("email_sequences").insert(rows_to_insert).execute()
    return result.data


def get_due_emails(user_id: str) -> List[Dict[str, Any]]:
    supabase = get_supabase()
    today = date.today().isoformat()
    
    result = supabase.table("email_sequences") \
        .select("*") \
        .eq("user_id", user_id) \
        .eq("status", "pending") \
        .lte("scheduled_date", today) \
        .order("scheduled_date", desc=False) \
        .execute()
    print(f"🔎 Raw result: {result.data}")
    return result.data


def mark_sent(email_id: str) -> Dict[str, Any]:
    supabase = get_supabase()
    today = date.today().isoformat()
    
    result = supabase.table("email_sequences") \
        .update({
            "status": "sent",
            "sent_date": today
        }) \
        .eq("id", email_id) \
        .execute()
    
    return result.data[0] if result.data else None


def get_all_sequences(user_id: str) -> List[Dict[str, Any]]:
    supabase = get_supabase()
    
    result = supabase.table("email_sequences") \
        .select("*") \
        .eq("user_id", user_id) \
        .order("created_at", desc=True) \
        .execute()
    
    return result.data


def delete_sequence(recipient_email: str, user_id: str) -> None:
    supabase = get_supabase()
    
    supabase.table("email_sequences") \
        .delete() \
        .eq("recipient_email", recipient_email) \
        .eq("user_id", user_id) \
        .execute()


def cancel_sequence(recipient_email: str, user_id: str) -> None:
    supabase = get_supabase()
    
    supabase.table("email_sequences") \
        .update({"status": "cancelled"}) \
        .eq("recipient_email", recipient_email) \
        .eq("user_id", user_id) \
        .eq("status", "pending") \
        .execute()


def get_sequence_by_recipient(user_id: str, recipient_email: str) -> List[Dict[str, Any]]:
    supabase = get_supabase()
    
    result = supabase.table("email_sequences") \
        .select("*") \
        .eq("user_id", user_id) \
        .eq("recipient_email", recipient_email) \
        .order("touch_number", desc=False) \
        .execute()
    
    return result.data