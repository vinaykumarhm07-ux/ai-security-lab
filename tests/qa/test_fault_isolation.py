"""The seeded fault must not be reachable over HTTP.

SUT_FAULT is read only from the server's environment at startup.
"""
import httpx
import pytest
from factories import SUT_URL, login_session_id


@pytest.mark.security
def test_api_spec_lists_no_fault_route():
    r = httpx.get(f"{SUT_URL}/openapi.json", timeout=5)
    assert r.status_code == 200
    paths = " ".join(r.json()["paths"].keys()).lower()
    assert "fault" not in paths


@pytest.mark.parametrize(
    "method,path",
    [
        ("POST", "/fault"),
        ("POST", "/faults"),
        ("POST", "/test/fault"),
        ("POST", "/test/faults"),
        ("GET", "/fault"),
        ("GET", "/faults"),
    ],
)
@pytest.mark.security
def test_no_fault_endpoint_exists(method, path):
    r = httpx.request(method, f"{SUT_URL}{path}", json={"fault": "shared_session"}, timeout=5)
    assert r.status_code == 404


@pytest.mark.security
def test_query_string_cannot_switch_the_fault_on(factory):
    tenant = factory.tenant("nofault")
    user_a = factory.user(tenant, "nofault_a")
    user_b = factory.user(tenant, "nofault_b")

    sid_a = login_session_id(user_a)
    r = httpx.post(
        f"{SUT_URL}/login?SUT_FAULT=shared_session",
        data={"email": user_b["email"], "password": user_b["password"]},
        timeout=5,
    )
    sid_b = r.cookies.get("session_id")

    assert sid_a != sid_b
