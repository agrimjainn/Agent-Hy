from fastapi import FastAPI, Request, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from orchestrator.agent_hy import AgentHy
from auth.google_auth import get_auth_url, handle_callback
from auth.session import create_token, decode_token
from db.conversation_repository import save_message, get_conversation_history, delete_conversation_history, get_supabase
from orchestrator.skill_provider import list_skills
from utils.file_extractor import extract_text
from agents.refiner_agent import refine_input
from db.skill_state_repository import get_state, save_state, clear_state


app = FastAPI(title="Agent Hy")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

agent = AgentHy()

class MessageRequest(BaseModel):
    message: str
    token: str
    file_content: str | None = None
    file_name: str | None = None
    refiner_active: bool = False

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/auth/login")
def login():
    return {"auth_url": get_auth_url()}

@app.get("/auth/callback")
async def callback(code: str):
    user = handle_callback(code)
    token = create_token(user["user_id"], user["email"])

    from skills.follow_up_sequence.scripts.run_followups import run_due_followups
    followup_message = await run_due_followups(user["user_id"])

    return {"token": token, "email": user["email"], "user_id": user["user_id"], "followup_notification": followup_message}

# @app.post("/api/message")
# async def handle_message(req: MessageRequest):
#     user = decode_token(req.token)
#     user_id = user["user_id"]

#     message = req.message
#     if req.file_content:
#         message = f"{message}\n\n[File: {req.file_name}]\n{req.file_content}"

#     save_message(user_id, "user", req.message)
#     response = await agent.handle(message, user_id)
#     save_message(user_id, "agent", response)

#     return {"response": response}

# NEW CODE THAT REFINES THE USER INPUR
@app.post("/api/message")
async def handle_message(req: MessageRequest):
    user = decode_token(req.token)
    user_id = user["user_id"]

    message = req.message
    if req.file_content:
        message = f"{message}\n\n[File: {req.file_name}\n{req.file_content}]"

    # check if waiting for refiner agent
    refiner_state = get_state(user_id, "refiner")

    if refiner_state.get("pending"):
        if message.strip().lower() in ["yes", "y"]:
            final_message = refiner_state.get("refined")
        else:
            final_message = refiner_state.get("original")
        clear_state(user_id, "refiner")

        save_message(user_id, "user", req.message)
        response = await agent.handle(final_message, user_id)
        save_message(user_id, "agent", response)
        return {"response": response}
    
    # if we have active skill then skip refing the user input OR SHOULD WE REFINE EACHA ND EVERY
    active_skills = list_skills()
    for skill_name in active_skills:
        state = get_state(user_id, skill_name)
        if state:
            save_message(user_id, "user", req.message)
            response = await agent.handle(message, user_id)
            save_message(user_id, "agent", response)
            return {"response": response}
        
    # refine input
    if req.refiner_active:
        refined = await refine_input(message=message)
        if refined.lower() == message.lower():
            save_message(user_id, "user", req.message)
            response = await agent.handle(message, user_id)
            save_message(user_id, "agent", response)
            return {"response": response}
        
        save_state(user_id, "refiner", {
            "pending": True,
            "original": message,
            "refined": refined
        })

        save_message(user_id, "user", req.message)
        confirmation = f"Refined version of your prompt is:\n\n_{refined}_\n\nReply **yes** to proceed or **no** to use your original message."
        save_message(user_id, "agent", confirmation)
        return {"response": confirmation}

@app.get("/api/history")
def get_history(token: str):
    user = decode_token(token)
    history = get_conversation_history(user["user_id"])
    return {"history": history}

@app.delete("/api/history")
def clear_history(token: str):
    user = decode_token(token)
    delete_conversation_history(user["user_id"])
    return {"status": "cleared"}

@app.delete("/api/skill_state")
def clear_skill_state(token: str):
    user = decode_token(token)
    sb = get_supabase()
    sb.table("skill_state").delete().eq("user_id", user["user_id"]).execute()
    return {"status":"cleared"}

@app.post("/api/prev_question")
async def prev_question(req: dict):
    from auth.session import decode_token
    from db.skill_state_repository import get_state, save_state
    user = decode_token(req["token"])
    user_id = user["user_id"]

    # find active skill
    for skill_name in ["cold_email"]:
        state = get_state(user_id, skill_name)
        if state:
            result = go_to_prev_question(state, skill_name, user_id)
            return {"response": result}

    return {"response": "No active task found."}

def go_to_prev_question(state: dict, skill: str, user_id: str) -> str:
    from db.skill_state_repository import save_state
    from skills.cold_email.scripts.write_email import QUESTIONS, TOTAL

    # find last answered question
    answered = [k for k, _ in QUESTIONS if k in state]

    if not answered:
        return "You're already at the first question."

    # remove last answered + reset pending to it
    last_key = answered[-1]
    state.pop(last_key)
    state["pending"] = last_key
    save_state(user_id, skill, state)

    idx = [i for i, (k, _) in enumerate(QUESTIONS) if k == last_key][0]
    question = QUESTIONS[idx][1]
    return f"Going back! Please re-enter:\n\n**Question {idx + 1} of {TOTAL}:**\n{question}"