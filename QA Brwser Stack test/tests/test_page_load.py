"""
test_page_load.py
=================
Suite 1 – Page Load & Performance Tests
Target: https://www.strategiceducation.com/

Checks:
  - HTTP 200 response from the server
  - Page title contains expected keyword(s)
  - DOM ready state reaches 'complete'
  - Page loads within the performance threshold
  - Critical above-the-fold elements are present in the DOM
  - No JavaScript console errors on load
  - Favicon is reachable
  - Meta description and charset are defined
"""

import time
import requests
import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import JavascriptException

from config.browsers import BASE_URL, PERFORMANCE_THRESHOLD, PAGE_LOAD_TIMEOUT


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _wait_for_page_ready(drv, timeout: int = PAGE_LOAD_TIMEOUT):
    """Block until document.readyState == 'complete'."""
    WebDriverWait(drv, timeout).until(
        lambda d: d.execute_script("return document.readyState") == "complete"
    )


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

class TestPageLoad:
    """Page load and basic availability tests."""

    # ── 1. HTTP status ────────────────────────────────────────────────────
    def test_http_200_response(self, driver, browser_config):
        """Server must return HTTP 200 for the homepage URL."""
        response = requests.head(BASE_URL, timeout=15, allow_redirects=True)
        assert response.status_code == 200, (
            f"[{browser_config['label']}] Expected HTTP 200, got {response.status_code}"
        )

    # ── 2. Page title ─────────────────────────────────────────────────────
    def test_page_title_contains_keyword(self, driver, browser_config):
        """Title must reference Strategic Education or SEI."""
        _wait_for_page_ready(driver)
        title = driver.title.lower()
        assert any(keyword in title for keyword in ["strategic education", "sei", "strayer", "capella"]), (
            f"[{browser_config['label']}] Unexpected page title: '{driver.title}'"
        )

    # ── 3. DOM ready state ────────────────────────────────────────────────
    def test_dom_ready_state_complete(self, driver, browser_config):
        """document.readyState must reach 'complete'."""
        _wait_for_page_ready(driver)
        state = driver.execute_script("return document.readyState")
        assert state == "complete", (
            f"[{browser_config['label']}] readyState is '{state}', expected 'complete'"
        )

    # ── 4. Load-time performance ──────────────────────────────────────────
    def test_page_loads_within_threshold(self, driver, browser_config):
        """
        Uses the Navigation Timing API to measure Time-To-Interactive.
        Falls back to a wall-clock measurement if the API is unavailable
        (e.g., some Android WebViews).
        """
        _wait_for_page_ready(driver)
        try:
            timing = driver.execute_script(
                "const t = window.performance.timing; "
                "return t.domInteractive - t.navigationStart;"
            )
            load_ms = int(timing)
            load_s  = load_ms / 1000
        except JavascriptException:
            # Fallback: crude wall-clock
            t0 = time.time()
            driver.refresh()
            _wait_for_page_ready(driver)
            load_s = time.time() - t0

        assert load_s <= PERFORMANCE_THRESHOLD, (
            f"[{browser_config['label']}] Page load time {load_s:.2f}s "
            f"exceeds threshold of {PERFORMANCE_THRESHOLD}s"
        )

    # ── 5. Above-the-fold critical elements ───────────────────────────────
    @pytest.mark.parametrize("selector,description", [
        ("body",            "body element"),
        ("header, #header, [role='banner']", "page header / banner"),
        ("nav, [role='navigation']",         "navigation element"),
        ("footer, #footer, [role='contentinfo']", "page footer"),
    ])
    def test_critical_element_present(self, driver, browser_config, selector, description):
        """DOM must contain each critical structural element."""
        _wait_for_page_ready(driver)
        elements = driver.find_elements(By.CSS_SELECTOR, selector)
        assert len(elements) > 0, (
            f"[{browser_config['label']}] Critical element '{description}' "
            f"(selector: {selector!r}) not found in DOM"
        )

    # ── 6. No critical JS errors on load ──────────────────────────────────
    def test_no_critical_js_errors(self, driver, browser_config):
        """
        Checks for SEVERE-level browser console errors.
        NOTE: BrowserStack exposes logs via get_log('browser') only on
        Chromium-based browsers; the test is skipped for Firefox and Safari.
        """
        browser = browser_config.get("browserName", "").lower()
        if browser not in ("chrome",):
            pytest.skip("Console log capture only supported on Chrome via WebDriver")

        _wait_for_page_ready(driver)
        try:
            logs = driver.get_log("browser")
        except Exception:
            pytest.skip("get_log('browser') not available on this session")

        severe_errors = [
            entry for entry in logs
            if entry.get("level") == "SEVERE"
            and "favicon" not in entry.get("message", "").lower()
        ]
        assert len(severe_errors) == 0, (
            f"[{browser_config['label']}] {len(severe_errors)} SEVERE console error(s):\n"
            + "\n".join(e["message"] for e in severe_errors)
        )

    # ── 7. Favicon reachable ──────────────────────────────────────────────
    def test_favicon_reachable(self, driver, browser_config):
        """Favicon link (if declared) must return a 2xx status."""
        _wait_for_page_ready(driver)
        favicon_url = driver.execute_script(
            "const link = document.querySelector(\"link[rel~='icon']\"); "
            "return link ? link.href : null;"
        )
        if not favicon_url:
            # Fall back to default /favicon.ico
            from urllib.parse import urljoin
            favicon_url = urljoin(BASE_URL, "/favicon.ico")

        resp = requests.head(favicon_url, timeout=10, allow_redirects=True)
        assert resp.status_code < 400, (
            f"[{browser_config['label']}] Favicon at {favicon_url} "
            f"returned HTTP {resp.status_code}"
        )

    # ── 8. Meta description present ───────────────────────────────────────
    def test_meta_description_present(self, driver, browser_config):
        """Page must declare a non-empty <meta name='description'>."""
        _wait_for_page_ready(driver)
        content = driver.execute_script(
            "const m = document.querySelector(\"meta[name='description']\"); "
            "return m ? m.getAttribute('content') : '';"
        )
        assert content and len(content.strip()) > 10, (
            f"[{browser_config['label']}] meta[description] is missing or too short: '{content}'"
        )

    # ── 9. Charset declared ───────────────────────────────────────────────
    def test_charset_declared(self, driver, browser_config):
        """Page must declare a character set (<meta charset>)."""
        _wait_for_page_ready(driver)
        charset = driver.execute_script(
            "const m = document.querySelector('meta[charset]'); "
            "return m ? m.getAttribute('charset') : document.characterSet;"
        )
        assert charset and charset.upper() in ("UTF-8", "UTF8"), (
            f"[{browser_config['label']}] Unexpected or missing charset: '{charset}'"
        )
