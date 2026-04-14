---
name: jira_ticket
description: Creates Jira or Asana tickets from conversations or prompts
metadata:
  triggers: jira, ticket, bug, task, feature, assign, create issue, todo
---

## Instructions
Extract the following from the user message:
- title
- description
- assignee (name or email)
- priority (Low, Medium, High)
- due_date (if mentioned)

return as JSON only. No extra text.

## Example Output
{
  "title": "Bug in login page",
  "description": "Users are unable to log in using their email",
  "assignee": "ravi@company.com",
  "priority": "High",
  "due_date": "2026-03-21"
}