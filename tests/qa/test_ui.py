"""UI automation: normal, failed and delayed API behaviour in the browser.

Network behaviour is controlled with Playwright route interception, not sleeps.
The seeded user (user_001) can use the equipment tool.
"""
import re

import pytest
from pages import LoginPage, WorkbenchPage
from playwright.sync_api import expect

SEEDED_EMAIL = "test.user@example.com"
SEEDED_PASSWORD = "test123"


@pytest.fixture
def workbench(page):
    """Log in as the seeded user and open the workbench."""
    LoginPage(page).open().login(SEEDED_EMAIL, SEEDED_PASSWORD)
    expect(page.get_by_text("Welcome")).to_be_visible()
    wb = WorkbenchPage(page)
    wb.open()
    expect(wb.ask).to_be_visible()
    return wb


# --- Normal behaviour ----------------------------------------------------------

@pytest.mark.smoke
def test_login_then_ask_returns_answer(page, workbench):
    workbench.ask_question("vibration")

    expect(workbench.answer).to_contain_text("Based on the available documents")
    expect(workbench.answer).to_contain_text("Machine vibration")
    expect(workbench.loading).to_be_hidden()
    expect(workbench.error).to_be_hidden()


@pytest.mark.regression
def test_ask_with_machine_sends_tool_request(page, workbench):
    with page.expect_response(re.compile(r".*/query\?.*machine_id=machine_001")) as info:
        workbench.ask_question("vibration", machine_id="machine_001")

    assert info.value.status == 200
    expect(workbench.answer).to_contain_text("Based on the available documents")


@pytest.mark.regression
def test_no_matching_document_shows_fallback(page, workbench):
    workbench.ask_question("zzz-no-such-term")
    expect(workbench.answer).to_have_text("I could not find relevant information.")


# --- Failed API behaviour --------------------------------------------------------

@pytest.mark.regression
def test_503_from_api_shows_error_and_no_answer(page, workbench):
    page.route(
        re.compile(r".*/query\?.*"),
        lambda route: route.fulfill(status=503, body="Service Unavailable"),
    )

    workbench.ask_question("vibration")

    expect(workbench.error).to_be_visible()
    expect(workbench.error).to_contain_text("HTTP 503")
    expect(workbench.answer).to_be_empty()
    expect(workbench.loading).to_be_hidden()


@pytest.mark.regression
def test_forbidden_tool_shows_error_not_data(page, workbench):
    # Simulated 403 (mocked response). The real server 403 is covered in test_auth.py.
    page.route(
        re.compile(r".*/query\?.*"),
        lambda route: route.fulfill(
            status=403,
            content_type="application/json",
            body='{"detail": "User is not authorized to execute this tool"}',
        ),
    )

    workbench.ask_question("vibration", machine_id="machine_001")

    expect(workbench.error).to_contain_text("HTTP 403")
    expect(workbench.answer).to_be_empty()


# --- Delayed API behaviour -------------------------------------------------------

@pytest.mark.regression
def test_delayed_response_shows_loading_then_answer(page, workbench):
    held = []
    page.route(re.compile(r".*/query\?.*"), lambda route: held.append(route))

    workbench.ask_question("vibration")

    # While the API is still pending: loading shown, button disabled, no answer yet.
    expect(workbench.loading).to_be_visible()
    expect(workbench.ask).to_be_disabled()
    expect(workbench.answer).to_be_empty()

    # Release the held request, then the UI must finish loading.
    assert len(held) == 1
    held[0].continue_()

    expect(workbench.answer).to_contain_text("Based on the available documents")
    expect(workbench.loading).to_be_hidden()
    expect(workbench.ask).to_be_enabled()


# --- Access control in the browser ---------------------------------------------

@pytest.mark.security
def test_workbench_redirects_to_login_without_session(page):
    page.goto("/workbench")
    expect(page).to_have_url(re.compile(r".*/login$"))


# --- Basic accessibility ------------------------------------------------------

@pytest.mark.regression
def test_login_form_has_accessible_names_and_heading(page):
    login = LoginPage(page).open()
    expect(page.get_by_role("heading", level=1, name="Sign in")).to_be_visible()
    expect(login.email).to_be_visible()
    expect(login.password).to_be_visible()
    expect(login.submit).to_be_enabled()


@pytest.mark.regression
def test_workbench_regions_have_live_roles(page, workbench):
    # The error box starts hidden, so include hidden elements in the lookup.
    expect(page.get_by_role("alert", include_hidden=True)).to_have_count(1)
    expect(page.get_by_role("status").first).to_be_attached()
    expect(page.get_by_role("heading", level=1, name="Equipment assistant")).to_be_visible()


# --- Regression spot check (structure, not pixels) -----------------------------
# This Playwright build has no pixel screenshot assertion for Python. This checks
# the accessibility tree of the login form. A pixel comparison needs an extra
# snapshot plugin; that is a separate decision.

@pytest.mark.regression
def test_login_form_structure_snapshot(page):
    LoginPage(page).open()
    expect(page.get_by_test_id("login-form")).to_match_aria_snapshot(
        """
        - textbox "Email"
        - textbox "Password"
        - button "Login"
        """
    )
