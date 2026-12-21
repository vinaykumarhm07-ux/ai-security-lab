"""In-memory synthetic state: tenants, users, sessions, documents, equipment.

All data is synthetic. Passwords are test-only values.
"""
import copy
from typing import Any

tenants: dict[str, dict] = {}
users: dict[str, dict] = {}
sessions: dict[str, dict] = {}
documents: list[dict] = []
tool_permissions: dict[str, list[str]] = {}
equipment_data: dict[str, dict] = {}


def _load_seed() -> None:
    tenants["tenant_001"] = {"name": "Alpha Corporation", "status": "active"}
    users["user_001"] = {
        "name": "Test User",
        "tenant_id": "tenant_001",
        "role": "member",
        "email": "test.user@example.com",
        "password": "test123",  # synthetic test credential only
    }
    sessions["session_001"] = {
        "user_id": "user_001",
        "tenant_id": "tenant_001",
        "active": True,
    }
    tool_permissions["user_001"] = ["get_equipment_status"]
    equipment_data["machine_001"] = {
        "status": "operational",
        "temperature": 65,
        "vibration": 2.1,
    }
    documents.extend([
        {
            "document_id": "doc_001",
            "tenant_id": "tenant_001",
            "content": "Alpha Corporation uses predictive maintenance to monitor industrial equipment.",
        },
        {
            "document_id": "doc_002",
            "tenant_id": "tenant_001",
            "content": "Machine vibration and temperature are important indicators of equipment health.",
        },
        {
            "document_id": "doc_003",
            "tenant_id": "tenant_002",
            "content": "Beta Corporation uses automated production monitoring.",
        },
    ])


_load_seed()
_SEED_SNAPSHOT: dict[str, Any] = {
    "tenants": copy.deepcopy(tenants),
    "users": copy.deepcopy(users),
    "sessions": copy.deepcopy(sessions),
    "documents": copy.deepcopy(documents),
    "tool_permissions": copy.deepcopy(tool_permissions),
    "equipment_data": copy.deepcopy(equipment_data),
}


def reset_state() -> None:
    """Restore every store to the seed snapshot. Keeps the same dict objects."""
    stores: list[tuple[dict[str, Any], str]] = [
        (tenants, "tenants"),
        (users, "users"),
        (sessions, "sessions"),
        (tool_permissions, "tool_permissions"),
        (equipment_data, "equipment_data"),
    ]
    for store, key in stores:
        store.clear()
        store.update(copy.deepcopy(_SEED_SNAPSHOT[key]))
    documents.clear()
    documents.extend(copy.deepcopy(_SEED_SNAPSHOT["documents"]))
