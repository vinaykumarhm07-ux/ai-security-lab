import httpx
import pytest
from factories import SUT_URL, SutFactory


def pytest_configure(config):
    config.addinivalue_line(
        "markers",
        "serial: test changes global SUT state; run alone with -m serial",
    )


def pytest_sessionstart(session):
    # Reset the SUT once per run. Only the main process does this;
    # xdist workers skip it so they do not wipe each other's data.
    if hasattr(session.config, "workerinput"):
        return
    try:
        with httpx.Client(base_url=SUT_URL, timeout=5) as c:
            r = c.post("/test/reset")
    except httpx.ConnectError:
        pytest.exit(f"SUT not reachable at {SUT_URL}. Start it first.", returncode=1)
    if r.status_code != 200:
        pytest.exit(
            "SUT is up but test endpoints are off. Start it with SUT_TEST_MODE=1.",
            returncode=1,
        )


@pytest.fixture
def factory(request):
    """Fresh factory per test, bound to this test's node id."""
    with httpx.Client(base_url=SUT_URL, timeout=5) as c:
        yield SutFactory(c, request.node.nodeid)


@pytest.fixture
def page_errors(page):
    """Collects JavaScript errors and console errors while the test runs."""
    errors = []
    page.on("pageerror", lambda exc: errors.append(f"pageerror: {exc}"))
    page.on(
        "console",
        lambda msg: errors.append(f"console.error: {msg.text}")
        if msg.type == "error"
        else None,
    )
    return errors


@pytest.fixture
def client():
    """Plain HTTP client for API tests (no browser)."""
    with httpx.Client(base_url=SUT_URL, timeout=5) as c:
        yield c
