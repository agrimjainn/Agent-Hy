from db.supabase_client import get_supabase

def save_message(user_id: str, role: str, message: str, type: str = "text", metadata: dict = None):
    sb = get_supabase()
    sb.table("conversations").insert({
        "user_id": user_id,
        "role": role,
        "message": message,
        "type": type,
        "metadata": metadata or {}
    }).execute()

def get_conversation_history(user_id: str, limit: int = 50) -> list:
    sb = get_supabase()
    result = sb.table("conversations") \
        .select("*") \
        .eq("user_id", user_id) \
        .order("created_at", desc=False) \
        .limit(limit) \
        .execute()
    return result.data

def delete_conversation_history(user_id: str):
    sb = get_supabase()
    sb.table("conversations").delete().eq("user_id", user_id).execute()