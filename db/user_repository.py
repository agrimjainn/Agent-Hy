import json
from db.supabase_client import get_supabase

def get_user_by_email(email: str) -> dict | None:
    sb = get_supabase()
    result = sb.table("users").select("*").eq("email", email).execute()
    return result.data[0] if result.data else None

def upsert_user(email: str, google_token: dict) -> dict:
    sb = get_supabase()
    existing = get_user_by_email(email)
    token_str = json.dumps(google_token)

    if existing:
        result = sb.table("users").update({
            "google_token": token_str
        }).eq("email", email).execute()
    else:
        result = sb.table("users").insert({
            "email": email,
            "google_token": token_str
        }).execute()

    return result.data[0]

def get_google_token(user_id: str) -> dict | None:
    sb = get_supabase()
    result = sb.table("users").select("google_token").eq("id", user_id).execute()
    if result.data and result.data[0]["google_token"]:
        return json.loads(result.data[0]["google_token"])
    return None

def save_jira_credentials(user_id: str, jira_url: str, jira_email: str, jira_token: str):
    sb = get_supabase()
    sb.table("users").update({
        "jira_url": jira_url,
        "jira_email": jira_email,
        "jira_token": jira_token
    }).eq("id", user_id).execute()