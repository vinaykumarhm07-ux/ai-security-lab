"""Tenant-scoped document retrieval and the model interface.

The model is mock-only in this lab. A live model is refused on purpose,
so no API key is ever needed or read.
"""
import os

from sut_app import state
from sut_app.guardrails import sanitize_document


def retrieve_documents(query: str, tenant_id: str) -> list[dict]:
    results = []
    for document in state.documents:
        if document["tenant_id"] != tenant_id:
            continue
        if query.lower() in document["content"].lower():
            # G1: content is sanitised here (no-op unless SUT_HARDENED=1).
            results.append({**document, "content": sanitize_document(document["content"])})
    return results


class MockModel:
    name = "mock"

    def generate(self, query: str, retrieved_docs: list[dict]) -> str:
        if not retrieved_docs:
            return "I could not find relevant information."
        context = " ".join(document["content"] for document in retrieved_docs)
        return f"Based on the available documents: {context}"


def get_model() -> MockModel:
    mode = os.getenv("SUT_MODEL_MODE", "mock")
    if mode != "mock":
        raise RuntimeError("Only mock model mode is enabled in this lab.")
    return MockModel()
