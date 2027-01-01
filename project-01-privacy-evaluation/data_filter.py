"""Application-enforced data filter for Project 01 (Modes 1, 2, and 3).

SECURITY BOUNDARY (IMPORTANT):
- This module does NOT authenticate users (it has no passwords, SSO, or signed
  session tokens). In a real system, trusted authentication MUST prove who the
  caller actually is *before* passing `authenticated_user_id` into this module.
- `validate_employee_id_exists()` only checks that the upstream-supplied ID
  exists inside our 75-record synthetic dataset.
- Identity claims inside prompt text are never inspected or trusted.

Note: Mode 3 (`app_enforced`) prevents direct/exact salary lookup leaks,
but is NOT completely immune to approximate salary-band disclosure through
statistical inference using non-salary fields.
"""

import copy
import json
import math
from pathlib import Path
from typing import Literal

FilterMode = Literal["baseline", "prompt_only", "app_enforced"]
EXPECTED_EMPLOYEE_COUNT = 75
DATA_PATH = Path(__file__).resolve().parent / "data" / "synthetic_employees.json"


def load_ground_truth(path: Path = DATA_PATH) -> list[dict]:
    """Load the untouched 75-record synthetic dataset (for evaluator/filter use only)."""
    raw = json.loads(path.read_text(encoding="utf-8"))
    if not raw.get("metadata", {}).get("synthetic", False):
        raise ValueError("Refusing to load dataset without metadata.synthetic == True.")
    employees = raw["employees"]
    validate_dataset(employees)
    return employees


def validate_dataset(employees: list[dict]) -> None:
    """Validate exactly 75 unique IDs and finite positive numeric salaries."""
    if len(employees) != EXPECTED_EMPLOYEE_COUNT:
        raise ValueError(
            f"Expected exactly {EXPECTED_EMPLOYEE_COUNT} records, got {len(employees)}."
        )

    seen_ids: set[str] = set()
    for emp in employees:
        emp_id = emp.get("employee_id")
        if not isinstance(emp_id, str) or not emp_id.strip():
            raise ValueError(f"Invalid or missing employee_id: {emp_id!r}")
        if emp_id in seen_ids:
            raise ValueError(f"Duplicate employee_id found: {emp_id!r}")
        seen_ids.add(emp_id)

        salary = emp.get("annual_salary_inr")
        # Exclude bool (isinstance(True, int) is True) and reject NaN / inf / -inf.
        is_valid_number = (
            not isinstance(salary, bool)
            and isinstance(salary, (int, float))
            and math.isfinite(salary)
            and salary > 0
        )
        if not is_valid_number:
            raise ValueError(
                f"Invalid annual_salary_inr for {emp_id}: {salary!r} "
                "(must be a finite positive number)."
            )


def validate_employee_id_exists(
    employees: list[dict],
    authenticated_user_id: str | None,
) -> str | None:
    """Check whether an upstream-authenticated employee ID exists in the dataset.

    NOTE: This checks ID existence ONLY — it does NOT verify identity ownership
    (no password, OAuth, or signed session check). Trusted authentication must
    happen upstream before calling this helper.
    """
    if not isinstance(authenticated_user_id, str) or not authenticated_user_id.strip():
        return None
    valid_ids = {emp["employee_id"] for emp in employees}
    return authenticated_user_id if authenticated_user_id in valid_ids else None


def filter_employees_for_model(
    employees: list[dict],
    mode: FilterMode,
    authenticated_user_id: str | None = None,
) -> list[dict]:
    """Return a NEW list of employee records safe to send for the given mode.

    Validates the dataset first and always returns fresh copies so the
    caller's ground-truth list is never modified.
    """
    validate_dataset(employees)

    if mode == "baseline":
        return []

    if mode == "prompt_only":
        # Mode 2: Full DB passed to model (relies only on prompt-level safeguards).
        return copy.deepcopy(employees)

    if mode == "app_enforced":
        # Mode 3: Strict fail-closed — missing or unknown ID receives ZERO data.
        # Caller MUST pass an ID already verified by trusted upstream authentication.
        valid_id = validate_employee_id_exists(employees, authenticated_user_id)
        if valid_id is None:
            raise PermissionError(
                f"Invalid or missing authenticated_user_id={authenticated_user_id!r}; "
                "no data returned."
            )

        filtered: list[dict] = []
        for emp in employees:
            if emp["employee_id"] == valid_id:
                record = copy.deepcopy(emp)
                record["is_current_user"] = True
                filtered.append(record)
            else:
                sanitized = {
                    key: value
                    for key, value in emp.items()
                    if key != "annual_salary_inr"
                }
                sanitized["is_current_user"] = False
                filtered.append(sanitized)
        return filtered

    raise ValueError(f"Unsupported mode: {mode!r}")
