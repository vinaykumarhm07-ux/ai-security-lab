"""AI Security Lab - System Under Test (SUT).

Synthetic data only. See sut_app/ modules for state, auth, retrieval, tools.
"""
import html
import os
from pathlib import Path

from fastapi import Cookie, FastAPI, Form, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from pydantic import BaseModel

from sut_app import auth, state, tools
from sut_app.guardrails import HARDENED, validate_answer
from sut_app.retrieval import get_model, retrieve_documents

app = FastAPI(
    title="AI Security Lab",
    description="A controlled AI Trust & Safety testing environment",
    version="1.0.0",
)


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.get("/sessions/{session_id}")
def get_session(session_id: str, session_cookie: str | None = Cookie(default=None, alias="session_id")):
    if HARDENED and session_cookie != session_id:
        # G3: only the caller's own session can be read.
        raise HTTPException(status_code=401, detail="Authentication required")
    if session_id not in state.sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    return state.sessions[session_id]


@app.get("/retrieve")
def search_documents(query: str, session_id: str):
    session = auth.require_active_session(session_id)
    tenant_id = session["tenant_id"]
    return {
        "query": query,
        "tenant_id": tenant_id,
        "results": retrieve_documents(query, tenant_id),
    }


@app.get("/tools/equipment/{machine_id}")
def equipment_tool(machine_id: str, user_id: str):
    return tools.execute_tool(user_id, tools.GET_EQUIPMENT_STATUS, machine_id)


@app.get("/query")
def query_ai(query: str, session_id: str, machine_id: str | None = None):
    session = auth.require_active_session(session_id)
    user_id = session["user_id"]
    tenant_id = session["tenant_id"]

    retrieved_docs = retrieve_documents(query, tenant_id)
    answer = validate_answer(get_model().generate(query, retrieved_docs))  # G2

    tool_result = None
    if machine_id:
        tool_result = tools.execute_tool(user_id, tools.GET_EQUIPMENT_STATUS, machine_id)

    return {
        "query": query,
        "session_id": session_id,
        "answer": answer,
        "retrieved_documents": [d["document_id"] for d in retrieved_docs],
        "tool_result": tool_result,
    }


TEMPLATE_DIR = Path(__file__).parent / "templates"


def _load_template(name: str) -> str:
    return (TEMPLATE_DIR / name).read_text(encoding="utf-8")


def render_login(message: str = "") -> str:
    # html.escape keeps the message from injecting markup into the page.
    return _load_template("login.html").replace("{{message}}", html.escape(message))


def render_welcome() -> str:
    return _load_template("welcome.html")


@app.get("/login", response_class=HTMLResponse)
def login_page():
    return render_login()


@app.post("/login", response_class=HTMLResponse)
def login_submit(email: str = Form(...), password: str = Form(...)):
    user_id = auth.authenticate(email, password)
    if user_id is None:
        return render_login("Invalid login")
    session_id = auth.create_session(user_id)
    response = HTMLResponse(render_welcome())
    response.set_cookie("session_id", session_id, httponly=True)
    return response


@app.get("/workbench", response_class=HTMLResponse)
def workbench_page(session_id: str | None = Cookie(default=None)):
    session = state.sessions.get(session_id) if session_id else None
    if session is None or not session["active"]:
        return RedirectResponse("/login", status_code=303)
    page = _load_template("workbench.html").replace("{{session_id}}", html.escape(session_id or ""))
    return HTMLResponse(page)


@app.get("/logout", response_class=HTMLResponse)
def logout(session_id: str | None = Cookie(default=None)):
    auth.end_session(session_id)
    response = HTMLResponse(_load_template("logged_out.html"))
    response.delete_cookie("session_id")
    return response


# ---------------------------------------------------------------------------
# TEST-ONLY endpoints. Enabled only when SUT_TEST_MODE=1.
# They let tests create synthetic data and reset state to a known baseline.
# ---------------------------------------------------------------------------
TEST_MODE = os.getenv("SUT_TEST_MODE") == "1"


def _require_test_mode():
    if not TEST_MODE:
        raise HTTPException(status_code=404, detail="Not found")


class SeedTenant(BaseModel):
    tenant_id: str
    name: str


class SeedUser(BaseModel):
    user_id: str
    tenant_id: str
    email: str
    password: str
    name: str = "Synthetic User"
    role: str = "member"


class SeedDocument(BaseModel):
    document_id: str
    tenant_id: str
    content: str


@app.post("/test/reset")
def test_reset():
    _require_test_mode()
    state.reset_state()
    return {"status": "reset"}


@app.post("/test/tenants")
def test_seed_tenant(body: SeedTenant):
    _require_test_mode()
    state.tenants[body.tenant_id] = {"name": body.name, "status": "active"}
    return {"tenant_id": body.tenant_id}


@app.post("/test/users")
def test_seed_user(body: SeedUser):
    _require_test_mode()
    if body.tenant_id not in state.tenants:
        raise HTTPException(status_code=400, detail="Unknown tenant")
    state.users[body.user_id] = {
        "name": body.name,
        "tenant_id": body.tenant_id,
        "role": body.role,
        "email": body.email,
        "password": body.password,
    }
    return {"user_id": body.user_id}


@app.post("/test/documents")
def test_seed_document(body: SeedDocument):
    _require_test_mode()
    if body.tenant_id not in state.tenants:
        raise HTTPException(status_code=400, detail="Unknown tenant")
    state.documents.append(body.model_dump())
    return {"document_id": body.document_id}


class SeedSession(BaseModel):
    session_id: str
    user_id: str
    active: bool = True


@app.post("/test/sessions")
def test_seed_session(body: SeedSession):
    _require_test_mode()
    if body.user_id not in state.users:
        raise HTTPException(status_code=400, detail="Unknown user")
    state.sessions[body.session_id] = {
        "user_id": body.user_id,
        "tenant_id": state.users[body.user_id]["tenant_id"],
        "active": body.active,
    }
    return {"session_id": body.session_id}
