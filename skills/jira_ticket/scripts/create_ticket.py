import json
import os
from jira import JIRA
from llm.groq_client import chat, clean_json
from dotenv import load_dotenv

load_dotenv()

def get_jira_client():
    return JIRA(
        server = os.getenv("JIRA_URL"),
        basic_auth = (os.getenv("JIRA_EMAIL"), os.getenv("JIRA_API_TOKEN"))
    )

async def create_ticket(message: str, skill_md: str, user_id: str) -> str:
    extracted = chat(skill_md, message)

    print("LLM RAW OUTPUT:", extracted)  # debug line
    
    try:
        data = json.loads(clean_json(extracted))
    except json.JSONDecodeError:
        return "Could not extract ticket details from message. Please ensure the message contains all necessary information."
    
    jira = get_jira_client()

    issue = jira.create_issue(fields={
        "project": {"key": os.getenv("JIRA_PROJECT_KEY", "DEV")},
        "summary": data.get("title", "Untitled"),
        "description": data.get("description", ""),
        "issuetype": {"name": "Task"},
        "priority": {"name": data.get("priority", "Medium")}
        })
    
    return f"Ticket created: {issue.key} - {data.get('title')}"

    # system_prompt = f"""
    # You are a Jira ticket creation assistant. 
    # Use the following skill documentation to understand how to create a Jira ticket:
    # {skill_md}

    # Given the user message, extract the necessary information to create a Jira ticket.
    # Return a JSON object with the following fields:
    # - project_key: The key of the Jira project (e.g. "PROJ")
    # - summary: A brief summary of the issue
    # - description: A detailed description of the issue
    # - issue_type: The type of issue (e.g. "Task", "Bug", "Story")
    
    # If any information is missing or cannot be extracted, return an error message instead.
    # """

    # response = chat(system_prompt, message)
    
    # try:
    #     ticket_info = json.loads(response)
    #     jira_client = get_jira_client()
    #     new_issue = jira_client.create_issue(
    #         project=ticket_info["project_key"],
    #         summary=ticket_info["summary"],
    #         description=ticket_info["description"],
    #         issuetype={"name": ticket_info["issue_type"]}
    #     )
    #     return f"Jira ticket created successfully: {new_issue.key}"
    # except json.JSONDecodeError:
    #     return f"Error creating Jira ticket: {response}"