from jira import JIRA
from db.user_repository import get_supabase

def get_client(user_id: str) -> JIRA:
    sb = get_supabase()
    result = sb.table("users").select("jira_url, jira_email, jira_token").eq("id", user_id).execute()
    if not result.data:
        raise Exception("No Jira credentials found. Please set up Jira first.")
    user = result.data[0]
    return JIRA(
        server=user["jira_url"],
        basic_auth=(user["jira_email"], user["jira_token"])
    )