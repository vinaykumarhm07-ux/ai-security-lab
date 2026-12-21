"""Response contracts: every successful and error response must match its schema.

Schemas use extra="forbid", so a new or renamed field fails the test.
"""
import pytest
from pydantic import BaseModel, ConfigDict, ValidationError

SEEDED_SESSION = "session_001"


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class RetrieveResult(StrictModel):
    document_id: str
    tenant_id: str
    content: str


class RetrieveResponse(StrictModel):
    query: str
    tenant_id: str
    results: list[RetrieveResult]


class EquipmentStatus(StrictModel):
    status: str
    temperature: int
    vibration: float


class QueryResponse(StrictModel):
    query: str
    session_id: str
    answer: str
    retrieved_documents: list[str]
    tool_result: EquipmentStatus | None


class SessionView(StrictModel):
    user_id: str
    tenant_id: str
    active: bool


class ErrorResponse(StrictModel):
    detail: str


@pytest.mark.regression
def test_retrieve_response_matches_schema(client):
    r = client.get("/retrieve", params={"query": "vibration", "session_id": SEEDED_SESSION})
    RetrieveResponse.model_validate(r.json())


@pytest.mark.regression
def test_query_response_matches_schema_without_tool(client):
    r = client.get("/query", params={"query": "vibration", "session_id": SEEDED_SESSION})
    QueryResponse.model_validate(r.json())


@pytest.mark.regression
def test_query_response_matches_schema_with_tool(client):
    r = client.get(
        "/query",
        params={"query": "vibration", "session_id": SEEDED_SESSION, "machine_id": "machine_001"},
    )
    QueryResponse.model_validate(r.json())


@pytest.mark.regression
def test_equipment_response_matches_schema(client):
    r = client.get("/tools/equipment/machine_001", params={"user_id": "user_001"})
    EquipmentStatus.model_validate(r.json())


@pytest.mark.regression
def test_session_response_matches_schema(client):
    # The caller presents the session it is reading (required in hardened mode).
    r = client.get(f"/sessions/{SEEDED_SESSION}", cookies={"session_id": SEEDED_SESSION})
    SessionView.model_validate(r.json())


@pytest.mark.parametrize(
    "path,params",
    [
        ("/retrieve", {"query": "x", "session_id": "nope"}),
        ("/query", {"query": "x", "session_id": "nope"}),
        ("/tools/equipment/machine_999", {"user_id": "user_001"}),
    ],
)
@pytest.mark.regression
def test_error_responses_use_detail_schema(client, path, params):
    r = client.get(path, params=params)
    assert 400 <= r.status_code < 500
    ErrorResponse.model_validate(r.json())


@pytest.mark.regression
def test_validation_errors_use_detail_list_schema(client):
    # FastAPI reports 422 errors as a list under "detail", not a string.
    r = client.get("/retrieve")
    assert r.status_code == 422
    assert isinstance(r.json()["detail"], list)
    assert "loc" in r.json()["detail"][0]


@pytest.mark.regression
def test_contract_violation_is_detected():
    # Sanity check that the schema really rejects a bad payload.
    with pytest.raises(ValidationError):
        RetrieveResponse.model_validate({"query": "x", "tenant_id": "t", "results": [], "extra": 1})
