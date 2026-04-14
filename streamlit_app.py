import streamlit as st
import requests

API_URL = "http://localhost:8000"

st.set_page_config(page_title="Agent Hy", page_icon="🤖", layout="wide")

st.markdown("""
    <style>
        /* Full page coverage */
        .main .block-container {
            max-width: 80% !important;
            padding-left: 1rem !important;
            padding-right: 1rem !important;
        }

        /* Chat container */
        .chat-container {
            height: calc(100vh - 300px);
            overflow-y: auto;
            display: flex;
            flex-direction: column;
            padding: 12px;
            border: 1px solid #1e293b;
            border-radius: 12px;
            margin-bottom: 10px;
            width: 100%;
            background-color: #0f172a;
        }

        /* User message */
        .user-msg {
            background-color: #2563eb;
            color: white;
            padding: 10px 16px;
            border-radius: 18px 18px 4px 18px;
            margin: 4px 0 4px auto;
            max-width: 75%;
            text-align: right;
            word-wrap: break-word;
        }

        /* Agent message */
        .agent-msg {
            background-color: #1e293b;
            color: #f1f5f9;
            padding: 10px 16px;
            border-radius: 18px 18px 18px 4px;
            margin: 4px auto 4px 0;
            max-width: 75%;
            word-wrap: break-word;
            white-space: pre-wrap;
        }

        /* Ticket card */
        .ticket-card {
            background-color: #1e293b;
            border: 1px solid #475569;
            border-radius: 12px;
            padding: 12px;
            margin-top: 8px;
            max-width: 75%;
        }

        /* Meeting card */
        .meeting-card {
            background-color: #1e293b;
            border: 1px solid #7c3aed;
            border-radius: 12px;
            padding: 12px;
            margin-top: 8px;
            max-width: 75%;
        }
        
        button[kind="secondary"] {
            border-radius: 8px;
            padding: 0.6em 1.2em;
            font-size: 1rem;
        }

        /* Glowing state */
        .glow {
            box-shadow: 0 0 15px #ffd700, 0 0 30px #ffcc00;
            border: 1px solid #ffdf00 !important;
            background-color: #fff7cc !important;
            color: black !important;
        }

        /* Non-glowing state */
        .no-glow {
            box-shadow: none !important;
            border: 1px solid #ccc !important;
        }
    </style>
""", unsafe_allow_html=True)

st.markdown("## 🤖 Agent Hy")
st.divider()

# ── Session State ─────────────────────────────────────────
if "token" not in st.session_state:
    st.session_state.token = None
if "email" not in st.session_state:
    st.session_state.email = None
if "messages" not in st.session_state:
    st.session_state.messages = []
# ADDED:
# In session state initialization add:
if "uploader_key" not in st.session_state:
    st.session_state.uploader_key = 0
if "refiner_active" not in st.session_state:
    st.session_state.refiner_active = False

# ── Auth Flow ─────────────────────────────────────────────
def load_history():
    if st.session_state.token:
        res = requests.get(f"{API_URL}/api/history", params={"token": st.session_state.token})
        if res.status_code == 200:
            history = res.json().get("history", [])
            st.session_state.messages = [
                {
                    "role": h["role"],
                    "content": h["message"],
                    "type": h.get("type", "text"),
                    **(h.get("metadata") or {})
                }
                for h in history
            ]

# handle OAuth callback
params = st.query_params
if "code" in params and not st.session_state.token:
    with st.spinner("Logging you in..."):
        res = requests.get(f"{API_URL}/auth/callback", params={"code": params["code"]})
        if res.status_code == 200:
            data = res.json()
            st.session_state.token = data["token"]
            st.session_state.email = data["email"]
            st.query_params.clear()
            load_history()
            
            # Check for follow-up notification
            followup_notification = data.get("followup_notification")
            if followup_notification:
                st.session_state.messages.append({
                    "role": "agent",
                    "content": followup_notification,
                    "type": "text"
                })
            
            st.rerun()

# ── Login Page ────────────────────────────────────────────
if not st.session_state.token:
    st.markdown("### Welcome to Agent Hy")
    st.markdown("Your hybrid AI assistant for tickets, meetings & more.")
    st.divider()
    if st.button("🔐 Sign in with Google"):
        res = requests.get(f"{API_URL}/auth/login")
        auth_url = res.json().get("auth_url")
        st.markdown(f'<meta http-equiv="refresh" content="0; url={auth_url}">', unsafe_allow_html=True)
    st.stop()

# ── Logged in ─────────────────────────────────────────────
st.markdown(f"Logged in as **{st.session_state.email}**")

if not st.session_state.messages:
    load_history()
    if not st.session_state.messages:
        st.session_state.messages = [{
            "role": "agent",
            "content": "Hi! I'm Agent Hy. I can create Jira tickets, schedule meetings, and more.",
            "type": "text"
        }]

def render_messages():
    html = '<div class="chat-container">'
    
    for msg in st.session_state.messages:
        if msg["role"] == "user":
            html += f'<div class="user-msg">{msg["content"]}</div>'
        else:
            html += f'<div class="agent-msg">{msg["content"]}</div>'
            if msg.get("type") == "ticket":
                html += f"""
                <div class="ticket-card">
                    <span style="background:#2563eb;color:white;padding:2px 8px;border-radius:999px;font-size:12px;">Jira Ticket</span>
                    <span style="color:#94a3b8;font-size:12px;margin-left:8px;">{msg.get('key','')}</span>
                    <p style="margin:8px 0 4px;font-size:14px;">{msg.get('title','')}</p>
                    <span style="color:#4ade80;font-size:12px;">✓ Created successfully</span>
                </div>"""
            elif msg.get("type") == "meeting":
                html += f"""
                <div class="meeting-card">
                    <span style="background:#7c3aed;color:white;padding:2px 8px;border-radius:999px;font-size:12px;">Meeting</span>
                    <p style="margin:8px 0 4px;font-size:14px;">{msg.get('title','')}</p>
                    <p style="color:#94a3b8;font-size:12px;">📅 {msg.get('slot','')}</p>
                    <span style="color:#4ade80;font-size:12px;">✓ Invites sent</span>
                </div>"""

    html += '</div>'
    st.markdown(html, unsafe_allow_html=True)

render_messages()

# ── Parse Response ────────────────────────────────────────
def parse_response(raw: str) -> dict:
    import re
    if "ticket created" in raw.lower():
        match = re.search(r"Ticket created: (\S+) — (.+)", raw)
        return {
            "role": "agent",
            "content": raw,
            "type": "ticket",
            "key": match.group(1) if match else "",
            "title": match.group(2) if match else "",
        }
    if "meeting" in raw.lower() and "scheduled" in raw.lower():
        match = re.search(r"Meeting '(.+)' scheduled at (.+) and", raw)
        return {
            "role": "agent",
            "content": raw,
            "type": "meeting",
            "title": match.group(1) if match else "",
            "slot": match.group(2) if match else "",
        }
    return {"role": "agent", "content": raw, "type": "text"}

# ── Input ─────────────────────────────────────────────────

st.divider()
# refiner_col, form_col = st.columns([1, 8])

# with refiner_col:
#     if st.button(
#         "✨ Refiner ON" if st.session_state.refiner_active else "✨ Refiner OFF",
#         help="Toggle input refinement"
#     ):
#         st.session_state.refiner_active = not st.session_state.refiner_active
#         st.rerun()
refiner_col, form_col = st.columns([1, 8])

with refiner_col:

    # Choose the active CSS class
    css_class = "glow" if st.session_state.refiner_active else "no-glow"

    # Inject a container with class
    st.markdown(f'<div class="{css_class}">', unsafe_allow_html=True)

    if st.button(
        "Refiner" if st.session_state.refiner_active else "Refiner",
        key="refiner_button",
        help="Toggle input refinement",
    ):
        st.session_state.refiner_active = not st.session_state.refiner_active
        st.rerun()

    st.markdown("</div>", unsafe_allow_html=True)

# ----------------------------
# Persistent File Uploader
# ----------------------------
uploaded_file = st.file_uploader(
    "Attach a file",
    type=["pdf", "docx", "xlsx", "txt", "png", "jpg", "jpeg"],
    key=f"file_uploader_{st.session_state.uploader_key}"
)

# ----------------------------
# Chat Input Area (Improved UI)
# ----------------------------
with st.form(key=f"chat_form_{st.session_state.uploader_key}", clear_on_submit=True):

    user_input = st.text_input(
        "Message",
        placeholder="Type your message or upload a file above…",
        label_visibility="collapsed"
    )

    col1, col2 = st.columns([4, 1])
    with col1:
        submitted = st.form_submit_button("Send")
    with col2:
        go_back = st.form_submit_button("⬅️ Prev")


# ----------------------------
# Handle "Prev" navigation
# ----------------------------
if go_back:
    res = requests.post(
        f"{API_URL}/api/prev_question",
        json={"token": st.session_state.token}
    )
    if res.status_code == 200:
        st.session_state.messages.append({
            "role": "agent",
            "content": res.json().get("response", ""),
            "type": "text"
        })
    st.rerun()


# ----------------------------
# Handle Sending Message
# ----------------------------
if submitted and (user_input.strip() or uploaded_file):

    # Extract file content if uploaded
    file_content = None
    file_name = None
    display_message = user_input

    if uploaded_file:
        import sys
        sys.path.insert(0, ".")
        from utils.file_extractor import extract_text

        file_bytes = uploaded_file.read()
        file_content = extract_text(file_bytes, uploaded_file.name)
        file_name = uploaded_file.name

        if not user_input.strip():
            display_message = f"📎 {uploaded_file.name}"
        else:
            display_message = f"{user_input} 📎 {uploaded_file.name}"

    # Save user message
    st.session_state.messages.append({
        "role": "user",
        "content": display_message,
        "type": "text"
    })

    # Build final combined message
    combined_message = user_input or "Here is the uploaded file, use it as my answer."
    if file_content:
        combined_message += f"\n\n[File: {file_name}]\n{file_content}"

    # Call backend
    with st.spinner("Agent Hy is thinking..."):
        try:
            res = requests.post(
                f"{API_URL}/api/message",
                json={
                    "message": combined_message,
                    "token": st.session_state.token,
                    "file_content": file_content,
                    "file_name": file_name,
                    "refiner_active": st.session_state.refiner_active
                }
            )
            parsed = parse_response(res.json().get("response", "No response."))
            st.session_state.messages.append(parsed)

        except Exception as e:
            st.session_state.messages.append({
                "role": "agent",
                "content": f"Error: {str(e)}",
                "type": "text"
            })

    # Reset uploader for next message
    st.session_state.uploader_key += 1
    st.rerun()


# ----------------------------
# Footer buttons (Logout, Clear, Stop)
# ----------------------------
col1, col2, col3 = st.columns([1, 1, 1])

with col1:
    if st.button("Logout"):
        st.session_state.token = None
        st.session_state.email = None
        st.session_state.messages = []
        st.rerun()

with col2:
    if st.button("🗑️ Clear Chat History"):
        res = requests.delete(
            f"{API_URL}/api/history",
            params={"token": st.session_state.token}
        )
        if res.status_code == 200:
            st.session_state.messages = [{
                "role": "agent",
                "content": "Chat history cleared. How can I help you?",
                "type": "text"
            }]
            st.rerun()

with col3:
    if st.button("⏹️ Stop Current Task"):
        requests.delete(
            f"{API_URL}/api/skill_state",
            params={"token": st.session_state.token}
        )
        st.session_state.messages.append({
            "role": "agent",
            "content": "Current task stopped. What would you like to do next?",
            "type": "text"
        })
        st.rerun()