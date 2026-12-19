"""Login, sessions and session checks.

Fault injection (test-controlled, NOT an HTTP endpoint):
  SUT_FAULT=shared_session  -> every login reuses one session id (seeded defect
                               for the cross-user state-corruption regression test).
"""
import os
import uuid

from fastapi import HTTPException

from sut_app import state

FAULT = os.getenv("SUT_FAULT", "")
SHARED_SESSION_ID = "sess_shared"


def authenticate(email: str, password: str) -> str | None:
    for user_id, user in state.users.items():
        if user.get("email") == email and user.get("password") == password:
            return user_id
    return None


def create_session(user_id: str) -> str:
    user = state.users[user_id]
    if FAULT == "shared_session":
        session_id = SHARED_SESSION_ID
    else:
        session_id = "sess_" + uuid.uuid4().hex
    state.sessions[session_id] = {
        "user_id": user_id,
        "tenant_id": user["tenant_id"],
        "active": True,
    }
    return session_id


def require_active_session(session_id: str) -> dict:
    if session_id not in state.sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    session = state.sessions[session_id]
    if not session["active"]:
        raise HTTPException(status_code=403, detail="Session is inactive")
    return session


def end_session(session_id: str | None) -> None:
    # Only remove sessions created by login; leave the seeded session alone
    if session_id and session_id.startswith("sess_"):
        state.sessions.pop(session_id, None)
