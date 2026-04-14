import json
from db.supabase_client import get_supabase

def get_state(user_id: str, skill: str) -> dict:
    sb = get_supabase()
    result = sb.table("skill_state").select("state").eq("user_id", user_id).eq("skill", skill).execute()
    if result.data:
        return result.data[0]["state"]
    return {}

def save_state(user_id: str, skill: str, state: dict):
    sb = get_supabase()
    existing = sb.table("skill_state").select("id").eq("user_id", user_id).eq("skill", skill).execute()

    if existing.data:
        sb.table("skill_state").update({
            "state": state,
            "updated_at": "now()"
        }).eq("user_id", user_id).eq("skill", skill).execute()
    else:
        sb.table("skill_state").insert({
            "user_id": user_id,
            "skill": skill,
            "state": state
        }).execute()

def clear_state(user_id: str, skill: str):
    sb = get_supabase()
    sb.table("skill_state").delete().eq("user_id", user_id).eq("skill", skill).execute()