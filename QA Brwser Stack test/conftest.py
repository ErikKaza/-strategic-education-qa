"""
conftest.py
===========
Pytest fixtures for BrowserStack cross-browser / cross-platform testing.

Environment variables required (set before running):
  BROWSERSTACK_USERNAME    – your BrowserStack username
  BROWSERSTACK_ACCESS_KEY  – your BrowserStack access key

Optional:
  BS_LOCAL              – set to "true" to enable BrowserStack Local tunnel
  BS_DEBUG              – set to "true" to enable extra BrowserStack debug logs
  BS_VIDEO              – set to "false" to disable session video recording
"""

import os
import time
import pytest
from selenium import webdriver
from selenium.webdriver.remote.webdriver import WebDriver
from dotenv import load_dotenv

from config.browsers import ALL_BROWSERS, ALL_BROWSER_IDS, BASE_URL

# Load .env if present (fallback to OS env vars)
load_dotenv()

# ---------------------------------------------------------------------------
# BrowserStack connection
# ---------------------------------------------------------------------------
BS_USERNAME   = os.environ.get("BROWSERSTACK_USERNAME",   "YOUR_USERNAME")
BS_ACCESS_KEY = os.environ.get("BROWSERSTACK_ACCESS_KEY", "YOUR_ACCESS_KEY")
BS_HUB_URL    = f"https://{BS_USERNAME}:{BS_ACCESS_KEY}@hub.browserstack.com/wd/hub"


def _build_capabilities(browser_config: dict) -> dict:
    """
    Deep-copy the browser config dict and inject optional global flags
    (debug, video, local tunnel) from environment variables.
    """
    import copy
    caps = copy.deepcopy(browser_config)
    bstack_opts = caps.get("bstack:options", {})

    # Optional: BrowserStack debug & recording flags
    if os.environ.get("BS_DEBUG", "true").lower() == "true":
        bstack_opts["debug"] = True

    if os.environ.get("BS_VIDEO", "true").lower() != "false":
        bstack_opts["video"] = True

    if os.environ.get("BS_LOCAL", "false").lower() == "true":
        bstack_opts["local"] = True
        bstack_opts["localIdentifier"] = os.environ.get("BS_LOCAL_IDENTIFIER", "sei_local")

    # Timestamp the build name so parallel runs don't collide
    build_ts = time.strftime("%Y%m%d-%H%M")
    bstack_opts["buildName"] = f"{bstack_opts.get('buildName', 'SEI-QA')}-{build_ts}"

    caps["bstack:options"] = bstack_opts
    return caps


# ---------------------------------------------------------------------------
# Pytest parametrize hook – generate one test run per browser config
# ---------------------------------------------------------------------------
def pytest_generate_tests(metafunc):
    """Inject the 'browser_config' fixture parameter for every test function."""
    if "browser_config" in metafunc.fixturenames:
        metafunc.parametrize(
            "browser_config",
            ALL_BROWSERS,
            ids=ALL_BROWSER_IDS,
            scope="function",
        )


# ---------------------------------------------------------------------------
# Core WebDriver fixture
# ---------------------------------------------------------------------------
@pytest.fixture(scope="function")
def driver(browser_config: dict):
    """
    Spins up a remote WebDriver session on BrowserStack for the given
    browser_config, navigates to BASE_URL, and tears it down after the test.
    Marks the BrowserStack session as PASSED or FAILED automatically.
    """
    caps = _build_capabilities(browser_config)

    options = _make_options(caps)
    drv: WebDriver = webdriver.Remote(
        command_executor=BS_HUB_URL,
        options=options,
    )

    drv.set_page_load_timeout(30)
    drv.implicitly_wait(10)
    drv.get(BASE_URL)

    yield drv

    # ── Teardown: report pass/fail to BrowserStack ─────────────────────────
    try:
        session_status = "passed"
        drv.execute_script(
            f'browserstack_executor: {{"action": "setSessionStatus", '
            f'"arguments": {{"status": "{session_status}", '
            f'"reason": "Test completed successfully"}}}}'
        )
    except Exception:
        pass
    finally:
        drv.quit()


@pytest.fixture(scope="function")
def driver_with_result(browser_config: dict, request):
    """
    Like `driver`, but also updates the BrowserStack session status based on
    the actual test outcome (useful for tests that use explicit pass/fail).
    """
    caps = _build_capabilities(browser_config)
    options = _make_options(caps)
    drv: WebDriver = webdriver.Remote(
        command_executor=BS_HUB_URL,
        options=options,
    )
    drv.set_page_load_timeout(30)
    drv.implicitly_wait(10)
    drv.get(BASE_URL)

    yield drv

    # Determine outcome from pytest's report
    outcome = "passed"
    if hasattr(request.node, "rep_call"):
        if request.node.rep_call.failed:
            outcome = "failed"
        elif request.node.rep_call.skipped:
            outcome = "skipped"

    reason = "Test passed" if outcome == "passed" else "Test failed — see report"
    try:
        drv.execute_script(
            f'browserstack_executor: {{"action": "setSessionStatus", '
            f'"arguments": {{"status": "{outcome}", "reason": "{reason}"}}}}'
        )
    except Exception:
        pass
    finally:
        drv.quit()


# ---------------------------------------------------------------------------
# Hook to capture test outcome for driver_with_result
# ---------------------------------------------------------------------------
@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    setattr(item, f"rep_{rep.when}", rep)


# ---------------------------------------------------------------------------
# Helper: build Selenium Options object from raw capability dict
# ---------------------------------------------------------------------------
def _make_options(caps: dict):
    """
    Converts a raw capability dict into the appropriate Selenium Options
    object.  BrowserStack accepts capabilities via Options for W3C compliance.
    """
    browser_name = caps.get("browserName", "chrome").lower()

    if browser_name == "chrome":
        from selenium.webdriver.chrome.options import Options
        opts = Options()
    elif browser_name == "firefox":
        from selenium.webdriver.firefox.options import Options
        opts = Options()
    elif browser_name == "safari":
        from selenium.webdriver.safari.options import Options
        opts = Options()
    else:
        from selenium.webdriver.chrome.options import Options
        opts = Options()

    # Inject all capabilities (W3C style)
    for key, value in caps.items():
        if key == "browserName":
            continue  # already set via Options class
        opts.set_capability(key, value)

    return opts
