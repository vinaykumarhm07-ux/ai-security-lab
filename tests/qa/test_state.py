"""State isolation regression tests.

Fail-first proof: run the SUT with SUT_FAULT=shared_session (seeded defect).
These tests must FAIL. Restart the SUT without the fault. They must PASS.
"""
import httpx
import pytest
from factories import SUT_URL, login_session_id


@pytest.mark.regression
def test_each_login_gets_its_own_session(factory):
    tenant = factory.tenant("state_sess")
    user_a = factory.user(tenant, "state_sess_a")
    user_b = factory.user(tenant, "state_sess_b")

    sid_a = login_session_id(user_a)
    sid_b = login_session_id(user_b)

    assert sid_a != sid_b


@pytest.mark.regression
def test_second_login_does_not_change_first_users_tenant(factory):
    tenant_a = factory.tenant("cross_a")
    tenant_b = factory.tenant("cross_b")
    doc_a = factory.document(tenant_a, "a-side")
    factory.document(tenant_b, "b-side")
    user_a = factory.user(tenant_a, "cross_user_a")
    user_b = factory.user(tenant_b, "cross_user_b")

    sid_a = login_session_id(user_a)
    login_session_id(user_b)  # second user logs in after the first

    with httpx.Client(base_url=SUT_URL, timeout=5) as c:
        r = c.get("/retrieve", params={"query": factory.token, "session_id": sid_a})

    assert r.status_code == 200
    assert r.json()["tenant_id"] == tenant_a
    assert [d["document_id"] for d in r.json()["results"]] == [doc_a]
