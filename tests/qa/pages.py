"""Page Object Model: one class per page. Tests talk to pages, not raw selectors.

Locators use roles, labels and data-testid. No CSS or XPath.
"""
from playwright.sync_api import Page


class LoginPage:
    def __init__(self, page: Page):
        self.page = page
        self.email = page.get_by_label("Email")
        self.password = page.get_by_label("Password")
        self.submit = page.get_by_role("button", name="Login")
        self.result = page.get_by_test_id("login-result")

    def open(self) -> "LoginPage":
        self.page.goto("/login")
        return self

    def login(self, email: str, password: str) -> None:
        self.email.fill(email)
        self.password.fill(password)
        self.submit.click()


class WorkbenchPage:
    def __init__(self, page: Page):
        self.page = page
        self.question = page.get_by_label("Question")
        self.machine_id = page.get_by_label("Machine ID (optional)")
        self.ask = page.get_by_test_id("ask-button")
        self.loading = page.get_by_test_id("loading")
        self.error = page.get_by_test_id("error")
        self.answer = page.get_by_test_id("answer")

    def open(self) -> "WorkbenchPage":
        self.page.goto("/workbench")
        return self

    def ask_question(self, question: str, machine_id: str | None = None) -> None:
        self.question.fill(question)
        if machine_id:
            self.machine_id.fill(machine_id)
        self.ask.click()
