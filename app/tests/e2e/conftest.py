"""Playwright fixtures: run the real app on a free port and fail any test that logs a browser error."""
import re
import socket
import threading
import time

import pytest


@pytest.fixture(scope="session")
def live_server():
    import uvicorn
    from server import app

    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning"))
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    deadline = time.time() + 15
    while not server.started:
        if time.time() > deadline:
            raise RuntimeError("test server did not start")
        time.sleep(0.05)
    yield f"http://127.0.0.1:{port}"
    server.should_exit = True
    thread.join(timeout=5)


@pytest.fixture
def app_page(page, live_server):
    """A page on the app with console errors collected; the test fails if any occur."""
    errors = []
    # a 400 is the API rejecting bad input on purpose (the UI shows the message); anything else is a bug
    expected = re.compile(r"status of 400 \(Bad Request\)")
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" and not expected.search(m.text) else None)
    page.on("pageerror", lambda e: errors.append(str(e)))
    # these tests type into the data box itself; the table of cells over it has its own tests (test_data_grid.py)
    page.add_init_script("try { localStorage.getItem('opstat-grid') || localStorage.setItem('opstat-grid', '\"text\"') } catch (e) {}")
    page.goto(live_server + "/")
    page.wait_for_selector(".nav-item", state="attached")   # groups start collapsed, so items are hidden
    page.errors = errors
    yield page
    assert not errors, f"browser errors: {errors}"
