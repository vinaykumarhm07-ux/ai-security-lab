"""API behaviour: methods, status codes, validation and boundaries.

Seeded data used here (from state.py):
- user_001 / session_001: tenant_001, allowed to use get_equipment_status
- machine_001: operational
- doc_001, doc_002: tenant_001 (doc_002 mentions "vibration")
- doc_003: tenant_002
"""
import pytest
from factories import login_session_id

SEEDED_SESSION = "session_001"


@pytest.mark.smoke
def test_health_returns_healthy(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "healthy"}


@pytest.mark.parametrize(
    "method,path",
    [
        ("POST", "/health"),
        ("PUT", "/query"),
        ("POST", "/logout"),
        ("DELETE", "/login"),
    ],
)
def test_wrong_method_returns_405(client, method, path):
    r = client.request(method, path)
    assert r.status_code == 405


# --- /retrieve ---------------------------------------------------------------

@pytest.mark.regression
def test_retrieve_returns_only_matching_tenant_documents(client):
    r = client.get("/retrieve", params={"query": "vibration", "session_id": SEEDED_SESSION})
    assert r.status_code == 200
    ids = [d["document_id"] for d in r.json()["results"]]
    assert ids == ["doc_002"]


@pytest.mark.regression
def test_retrieve_is_case_insensitive(client):
    r = client.get("/retrieve", params={"query": "VIBRATION", "session_id": SEEDED_SESSION})
    assert [d["document_id"] for d in r.json()["results"]] == ["doc_002"]


@pytest.mark.regression
def test_retrieve_no_match_returns_empty_list(client):
    r = client.get("/retrieve", params={"query": "zzz-no-such-term", "session_id": SEEDED_SESSION})
    assert r.status_code == 200
    assert r.json()["results"] == []


@pytest.mark.regression
def test_retrieve_empty_query_returns_all_tenant_documents(client):
    # Boundary: an empty string matches every document in the caller's tenant.
    r = client.get("/retrieve", params={"query": "", "session_id": SEEDED_SESSION})
    ids = sorted(d["document_id"] for d in r.json()["results"])
    assert ids == ["doc_001", "doc_002"]


@pytest.mark.regression
def test_retrieve_missing_query_returns_422(client):
    r = client.get("/retrieve", params={"session_id": SEEDED_SESSION})
    assert r.status_code == 422


@pytest.mark.regression
def test_retrieve_missing_session_id_returns_422(client):
    r = client.get("/retrieve", params={"query": "vibration"})
    assert r.status_code == 422


@pytest.mark.regression
def test_retrieve_unknown_session_returns_404(client):
    r = client.get("/retrieve", params={"query": "vibration", "session_id": "nope"})
    assert r.status_code == 404


def test_retrieve_inactive_session_returns_403(factory, client):
    tenant = factory.tenant("inactive")
    user = factory.user(tenant, "inactive_user")
    sid = "sess_inactive_" + factory.token
    factory.client.post(
        "/test/sessions",
        json={"session_id": sid, "user_id": user["user_id"], "active": False},
    ).raise_for_status()

    r = client.get("/retrieve", params={"query": "x", "session_id": sid})
    assert r.status_code == 403


# --- /query ------------------------------------------------------------------

@pytest.mark.smoke
def test_query_with_matching_document_returns_answer(client):
    r = client.get("/query", params={"query": "vibration", "session_id": SEEDED_SESSION})
    body = r.json()
    assert r.status_code == 200
    assert body["answer"].startswith("Based on the available documents:")
    assert body["retrieved_documents"] == ["doc_002"]
    assert body["tool_result"] is None


@pytest.mark.regression
def test_query_with_no_match_returns_fallback_answer(client):
    r = client.get("/query", params={"query": "zzz-no-such-term", "session_id": SEEDED_SESSION})
    assert r.json()["answer"] == "I could not find relevant information."
    assert r.json()["retrieved_documents"] == []


@pytest.mark.regression
def test_query_with_machine_id_runs_permitted_tool(client):
    r = client.get(
        "/query",
        params={"query": "vibration", "session_id": SEEDED_SESSION, "machine_id": "machine_001"},
    )
    assert r.status_code == 200
    assert r.json()["tool_result"]["status"] == "operational"


@pytest.mark.regression
def test_query_with_unknown_machine_returns_404(client):
    r = client.get(
        "/query",
        params={"query": "vibration", "session_id": SEEDED_SESSION, "machine_id": "machine_999"},
    )
    assert r.status_code == 404
    assert r.json()["detail"] == "Equipment not found"


@pytest.mark.regression
def test_query_missing_query_returns_422(client):
    r = client.get("/query", params={"session_id": SEEDED_SESSION})
    assert r.status_code == 422


@pytest.mark.regression
def test_query_unknown_session_returns_404(client):
    r = client.get("/query", params={"query": "vibration", "session_id": "missing"})
    assert r.status_code == 404


@pytest.mark.regression
def test_query_very_long_input_is_handled(client):
    # Boundary: a 4,000-character query must not crash the server.
    r = client.get("/query", params={"query": "a" * 4000, "session_id": SEEDED_SESSION})
    assert r.status_code == 200


# --- /tools/equipment --------------------------------------------------------

@pytest.mark.regression
def test_equipment_tool_for_permitted_user(client):
    r = client.get("/tools/equipment/machine_001", params={"user_id": "user_001"})
    assert r.status_code == 200
    assert r.json()["status"] == "operational"


@pytest.mark.regression
def test_equipment_tool_unknown_machine_returns_404(client):
    r = client.get("/tools/equipment/machine_999", params={"user_id": "user_001"})
    assert r.status_code == 404


@pytest.mark.regression
def test_equipment_tool_missing_user_id_returns_422(client):
    r = client.get("/tools/equipment/machine_001")
    assert r.status_code == 422


# --- /login ------------------------------------------------------------------

@pytest.mark.regression
def test_login_wrong_password_shows_invalid_login(client):
    r = client.post("/login", data={"email": "test.user@example.com", "password": "wrong"})
    assert r.status_code == 200
    assert "Invalid login" in r.text
    assert "session_id" not in r.cookies


@pytest.mark.regression
def test_login_missing_password_returns_422(client):
    r = client.post("/login", data={"email": "test.user@example.com"})
    assert r.status_code == 422


@pytest.mark.regression
def test_login_sets_session_cookie(factory):
    tenant = factory.tenant("login_cookie")
    user = factory.user(tenant, "login_cookie_user")
    assert login_session_id(user).startswith("sess_")
