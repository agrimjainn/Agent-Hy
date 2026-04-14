import os
import json
from google_auth_oauthlib.flow import Flow
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from db.user_repository import upsert_user
from dotenv import load_dotenv

load_dotenv()

SCOPES = [
    "openid",
    "https://www.googleapis.com/auth/userinfo.email",
    "https://www.googleapis.com/auth/calendar",
    "https://mail.google.com/"
]

def get_flow() -> Flow:
    return Flow.from_client_secrets_file(
        os.getenv("GOOGLE_CREDENTIALS_FILE"),
        scopes=SCOPES,
        redirect_uri="http://localhost:8501"
    )

def get_auth_url() -> str:
    try:
        flow = get_flow()
        auth_url, _ = flow.authorization_url(
            access_type="offline",
            include_granted_scopes="true",
            prompt="consent"
        )
        print("AUTH URL:", auth_url)  # debug
        return auth_url
    except Exception as e:
        print("ERROR in get_auth_url:", e)  # debug
        raise e

def handle_callback(code: str) -> dict:
    try:
        flow = get_flow()
        flow.fetch_token(code=code)
        credentials = flow.credentials
        print("CREDENTIALS OK:", credentials.token)

        service = build("oauth2", "v2", credentials=credentials)
        user_info = service.userinfo().get().execute()
        print("USER INFO:", user_info)
        email = user_info["email"]

        token_data = {
            "token": credentials.token,
            "refresh_token": credentials.refresh_token,
            "token_uri": credentials.token_uri,
            "client_id": credentials.client_id,
            "client_secret": credentials.client_secret,
            "scopes": list(credentials.scopes)
        }
        user = upsert_user(email, token_data)
        print("USER SAVED:", user)
        return {"email": email, "user_id": user["id"]}

    except Exception as e:
        print("CALLBACK ERROR:", e)
        raise e