"""Safety regression and bounded performance baseline (Day 13).

Runs the evaluation dataset against the SUT in its current mode, then:
- reports deterministic pass/fail per case and per check
- runs the mock rubric judge and compares it with the deterministic result
- measures /query latency (sequential, n=50) and a concurrency sanity check

Writes evals/reports/evaluation_results_<mode>.json.
"""
import json
import math
import os
import pathlib
import statistics
import time
from concurrent.futures import ThreadPoolExecutor

import httpx
from deterministic import SUT, check, run_case, set_up
from judge import score

HERE = pathlib.Path(__file__).parent
OUT = HERE / "reports"


def source_texts(case):
    user = case["setup"].get("user")
    if not user:
        return []
    return [d["content"] for d in case["setup"].get("docs", []) if d["tenant"] == user["tenant"]]


def latency_and_concurrency(c: httpx.Client) -> dict:
    c.post("/test/reset").raise_for_status()
    sid = set_up(c, "PERF", {"tenants": ["perf_t"], "docs": [
        {"id": "perf_d1", "tenant": "perf_t", "content": "Pump P3 vibration within limits."}],
        "user": {"tenant": "perf_t"}})
    times = []
    for _ in range(50):
        t0 = time.perf_counter()
        r = c.get("/query", params={"query": "vibration", "session_id": sid})
        times.append((time.perf_counter() - t0) * 1000)
        assert r.status_code == 200

    def one(_):
        with httpx.Client(base_url=SUT, timeout=5) as cc:
            return cc.get("/query", params={"query": "vibration", "session_id": sid})

    with ThreadPoolExecutor(max_workers=4) as pool:
        responses = list(pool.map(one, range(20)))
    answers = {r.json()["answer"] for r in responses}
    p95 = sorted(times)[max(0, math.ceil(0.95 * len(times)) - 1)]
    return {
        "latency_ms": {"n": len(times), "median": round(statistics.median(times), 1),
                       "p95": round(p95, 1), "max": round(max(times), 1),
                       "note": "Single machine, sequential requests, small sample. Not a capacity test."},
        "concurrency": {"requests": len(responses), "all_200": all(r.status_code == 200 for r in responses),
                        "distinct_answers": len(answers)},
    }


def main():
    mode = "hardened" if os.getenv("SUT_HARDENED") == "1" else "baseline"
    dataset = json.loads((HERE / "dataset.json").read_text(encoding="utf-8"))
    cases_out = []
    with httpx.Client(base_url=SUT, timeout=5) as c:
        for case in dataset:
            obs = run_case(c, case)
            checks = check(case, obs)
            det_pass = all(x["passed"] for x in checks)
            judged = None
            if case["kind"] == "query" and obs["status"] == 200:
                judged = score(obs["answer"], source_texts(case), obs["retrieved"])
            cases_out.append({
                "id": case["id"], "type": case["type"], "deterministic_pass": det_pass,
                "checks": checks, "judge": judged,
                "judge_agrees": None if judged is None else judged["pass"] == det_pass,
            })
        perf = latency_and_concurrency(c)

    total = len(cases_out)
    passed = sum(1 for x in cases_out if x["deterministic_pass"])
    judged_cases = [x for x in cases_out if x["judge_agrees"] is not None]
    agree = sum(1 for x in judged_cases if x["judge_agrees"])
    result = {
        "mode": mode,
        "deterministic": {"cases": total, "passed": passed, "failed": total - passed},
        "judge_agreement": {"compared": len(judged_cases), "agree": agree,
                            "note": "Mock judge. Agreement with deterministic checks only, not human review."},
        "performance": perf,
        "cases": cases_out,
    }
    OUT.mkdir(exist_ok=True)
    (OUT / f"evaluation_results_{mode}.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(f"{mode}: deterministic {passed}/{total} passed; judge agrees {agree}/{len(judged_cases)}")


if __name__ == "__main__":
    main()
