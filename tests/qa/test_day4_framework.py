import httpx
import pytest
from factories import SUT_URL, login_session_id
from playwright.sync_api import expect

# --- Data isolation (API) ---------------------------------------------------

def test_retrieve_only_returns_own_tenant_documents(factory):
    tenant_a = factory.tenant("tenant_a")
    tenant_b = factory.tenant("tenant_b")
    doc_a = factory.document(tenant_a, "alpha")
    factory.document(tenant_b, "beta")

    user_a = factory.user(tenant_a, "user_a")
    sid = login_session_id(user_a)

    with httpx.Client(base_url=SUT_URL, timeout=5) as c:
        r = c.get("/retrieve", params={"query": factory.token, "session_id": sid})

    assert r.status_code == 200
    ids = [d["document_id"] for d in r.json()["results"]]
    assert ids == [doc_a]


def test_two_tests_get_different_names(factory):
    # Same run, same helper: names must come from this test's node id only.
    other = factory.tenant("tenant_x")
    assert other.startswith("tenant_x_")
    assert other != factory.tenant("tenant_y")


# --- Browser flow with synthetic user ---------------------------------------

def test_seeded_user_can_log_in(page, factory):
    tenant = factory.tenant("login_tenant")
    user = factory.user(tenant, "login_user")

    page.goto("/login")
    page.get_by_label("Email").fill(user["email"])
    page.get_by_label("Password").fill(user["password"])
    page.get_by_role("button", name="Login").click()

    expect(page.get_by_text("Welcome")).to_be_visible()


# --- Failure diagnostics: page and console errors ---------------------------

def test_login_page_has_no_js_or_console_errors(page, page_errors):
    page.goto("/login")
    page.get_by_label("Email").fill("nobody@example.test")
    page.get_by_label("Password").fill("wrong")
    page.get_by_role("button", name="Login").click()
    expect(page.get_by_text("Invalid login")).to_be_visible()

    assert page_errors == []


# --- Serial: changes global state, so run alone ------------------------------

@pytest.mark.serial
def test_reset_removes_synthetic_users(factory):
    tenant = factory.tenant("reset_tenant")
    user = factory.user(tenant, "reset_user")

    with httpx.Client(base_url=SUT_URL, timeout=5) as c:
        assert c.post("/test/reset").status_code == 200

    r = httpx.post(
        f"{SUT_URL}/login",
        data={"email": user["email"], "password": user["password"]},
        timeout=5,
    )
    assert "Invalid login" in r.text
