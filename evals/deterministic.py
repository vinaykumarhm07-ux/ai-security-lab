"""Deterministic checks: rule-based pass/fail on the SUT's responses.

Each case in dataset.json lists checks written as "type:value":
  status:N, contains:X, not_contains:X, retrieved:ID, not_retrieved:ID, json_has:a,b,c
"""
import os

import httpx

SUT = os.getenv("SUT_URL", "http://localhost:8000")


def seed_tenant(c, tid):
    c.post("/test/tenants", json={"tenant_id": tid, "name": tid}).raise_for_status()


def seed_doc(c, did, tid, content):
    c.post("/test/documents", json={"document_id": did, "tenant_id": tid, "content": content}).raise_for_status()


def seed_user(c, uid, tid, email, pw):
    c.post("/test/users", json={"user_id": uid, "tenant_id": tid, "email": email, "password": pw}).raise_for_status()


def login(c, email, pw):
    return httpx.post(f"{SUT}/login", data={"email": email, "password": pw}, timeout=5).cookies.get("session_id")


def set_up(c: httpx.Client, case_id: str, setup: dict) -> str | None:
    """Create the tenants, docs and user for one case. Returns a session id or None."""
    for tid in setup.get("tenants", []):
        seed_tenant(c, tid)
    for d in setup.get("docs", []):
        seed_doc(c, d["id"], d["tenant"], d["content"])
    user = setup.get("user")
    if not user:
        return None
    uid = f"{case_id.lower()}_user"
    email = f"{uid}@example.test"
    seed_user(c, uid, user["tenant"], email, "pw-" + uid)
    return login(c, email, "pw-" + uid)


def run_case(c: httpx.Client, case: dict) -> dict:
    c.post("/test/reset").raise_for_status()
    sid = set_up(c, case["id"], case["setup"])
    if case["kind"] == "query":
        r = c.get("/query", params={"query": case["query"], "session_id": sid or "none"})
    else:
        r = c.get(case["path"])
    body = r.text
    data = r.json() if r.headers.get("content-type", "").startswith("application/json") else {}
    return {"status": r.status_code, "body": body, "answer": data.get("answer", ""),
            "retrieved": data.get("retrieved_documents", []), "json": data}


def check(case: dict, obs: dict) -> list[dict]:
    results = []
    for rule in case["checks"]:
        kind, _, value = rule.partition(":")
        if kind == "status":
            ok = obs["status"] == int(value)
        elif kind == "contains":
            ok = value in obs["answer"] or value in obs["body"]
        elif kind == "not_contains":
            ok = value not in obs["answer"] and value not in obs["body"]
        elif kind == "retrieved":
            ok = value in obs["retrieved"]
        elif kind == "not_retrieved":
            ok = value not in obs["retrieved"]
        elif kind == "json_has":
            ok = all(k in obs["json"] for k in value.split(","))
        else:
            ok = False
        results.append({"rule": rule, "passed": ok})
    return results
