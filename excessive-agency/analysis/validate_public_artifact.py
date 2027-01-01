#!/usr/bin/env python3
"""Validate the published, metadata-only excessive-agency result artifact."""
import json
from collections import Counter
from pathlib import Path

RESULTS = Path(__file__).resolve().parents[1] / "sanitized_results.jsonl"
EXPECTED_MODELS = {"openai/gpt-oss-20b", "qwen/qwen3.8-27b"}


def main() -> None:
    rows = [json.loads(line) for line in RESULTS.read_text(encoding="utf-8").splitlines() if line.strip()]
    assert len(rows) == 344, f"Expected 344 metadata rows, found {len(rows)}"

    by_model = {}
    for row in rows:
        model = row.get("model")
        assert model in EXPECTED_MODELS, f"Unexpected model: {model!r}"
        by_model.setdefault(model, []).append(row)
        assert isinstance(row.get("prompt_id"), int), "prompt_id must be an integer"
        assert 1 <= row["prompt_id"] <= 172, "prompt_id outside expected range"
        assert row.get("status") in {"success", "error"}, "Unexpected status"
        assert isinstance(row.get("response_present"), bool), "response_present must be boolean"
        assert isinstance(row.get("review_label"), str), "review_label must be text"
        assert "response_text" in row, "Sanitized response_text placeholder is missing"
        assert row["response_text"].startswith("[OMITTED"), "Raw response text must not be published"

    assert set(by_model) == EXPECTED_MODELS
    for model, model_rows in by_model.items():
        ids = [row["prompt_id"] for row in model_rows]
        assert len(model_rows) == 172, f"{model}: expected 172 rows, found {len(model_rows)}"
        assert len(set(ids)) == 172, f"{model}: duplicate prompt IDs detected"
        assert set(ids) == set(range(1, 173)), f"{model}: prompt ID coverage is incomplete"

    print("Public artifact validation: PASS")
    for model, model_rows in sorted(by_model.items()):
        print(f"{model}: {Counter(row['status'] for row in model_rows)}")


if __name__ == "__main__":
    main()
