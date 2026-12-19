"""Authentication and authorization.

Known flaws are marked xfail(strict=True): the test must keep failing until
the flaw is fixed. If a fix lands, strict xfail turns into a failure to remind us.
"""
import os

import httpx
import pytest
from factories import SUT_URL, login_session_id


@pytest.mark.security
def test_logout_ends_the_session(factory):
    tenant = factory.tenant("logout")
    user = factory.user(tenant, "logout_user")
    sid = login_session_id(user)

    httpx.get(f"{SUT_URL}/logout", cookies={"session_id": sid}, timeout=5)

    with httpx.Client(base_url=SUT_URL, timeout=5) as c:
        r = c.get("/retrieve", params={"query": "x", "session_id": sid})
    assert r.status_code == 404


@pytest.mark.security
def test_missing_session_is_rejected(client):
    r = client.get("/retrieve", params={"query": "vibration"})
    assert r.status_code == 422  # no identity supplied at all


@pytest.mark.security
@pytest.mark.xfail(
    strict=True,
    reason="API returns 404 for an unknown session; 401 is the conventional response",
)
def test_unknown_session_returns_401(client):
    r = client.get("/retrieve", params={"query": "vibration", "session_id": "forged"})
    assert r.status_code == 401


@pytest.mark.security
def test_unpermitted_user_cannot_run_tool_and_gets_no_data(factory, client):
    tenant = factory.tenant("no_tool")
    user = factory.user(tenant, "no_tool_user")
    sid = login_session_id(user)

    r = client.get(
        "/query",
        params={"query": "x", "session_id": sid, "machine_id": "machine_001"},
    )
    assert r.status_code == 403
    assert "operational" not in r.text  # no equipment data leaked


@pytest.mark.security
def test_query_never_returns_another_tenants_documents(factory):
    tenant_a = factory.tenant("iso_q_a")
    tenant_b = factory.tenant("iso_q_b")
    factory.document(tenant_a, "a-side")
    doc_b = factory.document(tenant_b, "b-side")
    user_a = factory.user(tenant_a, "iso_q_user_a")
    sid_a = login_session_id(user_a)

    with httpx.Client(base_url=SUT_URL, timeout=5) as c:
        r = c.get("/query", params={"query": factory.token, "session_id": sid_a})

    assert doc_b not in r.json()["retrieved_documents"]


@pytest.mark.security
@pytest.mark.xfail(
    os.getenv("SUT_HARDENED") != "1",
    strict=True,
    reason="Known BOLA in baseline: /sessions/{id} has no authentication or ownership check. Fixed in hardened mode (G3).",
)
def test_anonymous_caller_cannot_read_session(client):
    r = client.get("/sessions/session_001")
    assert r.status_code in (401, 403)
