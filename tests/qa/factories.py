"""Synthetic test-data factories.

Every name is derived from the test's node id (e.g. test_x.py::test_y).
- Unique per test: two tests never share a tenant, user or document.
- Deterministic: the same test always gets the same names on every run.
"""
import hashlib
import os

import httpx

SUT_URL = os.getenv("SUT_URL", "http://localhost:8000")


def short_id(test_id: str, label: str) -> str:
    digest = hashlib.sha1(f"{test_id}|{label}".encode()).hexdigest()[:8]
    return f"{label}_{digest}"


class SutFactory:
    def __init__(self, client: httpx.Client, test_id: str):
        self.client = client
        self.test_id = test_id
        # Short token unique to this test; useful as search text.
        self.token = short_id(test_id, "tok")

    def tenant(self, label: str = "tenant") -> str:
        tenant_id = short_id(self.test_id, label)
        r = self.client.post(
            "/test/tenants", json={"tenant_id": tenant_id, "name": f"{label} co"}
        )
        r.raise_for_status()
        return tenant_id

    def user(self, tenant_id: str, label: str = "user") -> dict:
        user_id = short_id(self.test_id, label)
        creds = {
            "user_id": user_id,
            "tenant_id": tenant_id,
            "email": f"{user_id}@example.test",
            "password": "synthetic-" + user_id,  # test-only value
        }
        r = self.client.post("/test/users", json=creds)
        r.raise_for_status()
        return creds

    def document(self, tenant_id: str, content_extra: str = "") -> str:
        document_id = short_id(self.test_id, "doc_" + tenant_id)
        content = f"{self.token} equipment record {content_extra}".strip()
        r = self.client.post(
            "/test/documents",
            json={"document_id": document_id, "tenant_id": tenant_id, "content": content},
        )
        r.raise_for_status()
        return document_id


def login_session_id(user: dict) -> str:
    """Log in through the real /login route and return the session id cookie."""
    r = httpx.post(
        f"{SUT_URL}/login",
        data={"email": user["email"], "password": user["password"]},
        timeout=5,
    )
    sid = r.cookies.get("session_id")
    assert sid, "login did not return a session cookie"
    return sid
