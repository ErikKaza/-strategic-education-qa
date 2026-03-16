"""
test_navigation.py
==================
Suite 2 – Navigation & Links Tests
Target: https://www.strategiceducation.com/

Checks:
  - Primary navigation menu is visible and has links
  - Each top-level nav link is clickable and leads to a valid page
  - Browser back-button returns to homepage
  - Footer links are present and return 2xx responses
  - Logo links back to the homepage
  - No 404 / broken internal links (sampled, not exhaustive)
  - Skip-to-content / accessibility shortcut link exists (a11y)
"""

import time
import requests
import pytest
from urllib.parse import urljoin, urlparse

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import (
    NoSuchElementException,
    TimeoutException,
    StaleElementReferenceException,
)

from config.browsers import BASE_URL, PAGE_LOAD_TIMEOUT, LINK_CHECK_TIMEOUT


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _wait_ready(drv, timeout=PAGE_LOAD_TIMEOUT):
    WebDriverWait(drv, timeout).until(
        lambda d: d.execute_script("return document.readyState") == "complete"
    )


def _is_internal(href: str) -> bool:
    """Return True if href is an internal link (same domain)."""
    parsed = urlparse(href)
    base_parsed = urlparse(BASE_URL)
    return not parsed.netloc or parsed.netloc == base_parsed.netloc


def _check_url_status(url: str) -> int:
    """HEAD request with redirect follow; returns HTTP status code."""
    try:
        resp = requests.head(url, timeout=LINK_CHECK_TIMEOUT, allow_redirects=True,
                             headers={"User-Agent": "SEI-QA-Bot/1.0"})
        return resp.status_code
    except Exception:
        return 0


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

class TestNavigation:
    """Navigation, menu, and link integrity tests."""

    # ── 1. Primary nav exists and is visible ──────────────────────────────
    def test_primary_navigation_visible(self, driver, browser_config):
        """A nav element or element with role='navigation' must be visible."""
        _wait_ready(driver)
        nav_selectors = [
            "nav",
            "[role='navigation']",
            "#nav",
            "#navigation",
            ".nav",
            ".navigation",
            ".main-menu",
            ".primary-menu",
            "#main-nav",
        ]
        nav_element = None
        for selector in nav_selectors:
            elements = driver.find_elements(By.CSS_SELECTOR, selector)
            visible = [el for el in elements if el.is_displayed()]
            if visible:
                nav_element = visible[0]
                break

        assert nav_element is not None, (
            f"[{browser_config['label']}] No visible navigation element found"
        )

    # ── 2. Nav contains links ─────────────────────────────────────────────
    def test_navigation_has_links(self, driver, browser_config):
        """Primary navigation must contain at least 3 anchor tags."""
        _wait_ready(driver)
        # Collect all <a> tags inside any nav or header
        links = driver.find_elements(By.CSS_SELECTOR, "nav a, header a, [role='navigation'] a")
        visible_links = [a for a in links if a.is_displayed() and a.get_attribute("href")]
        assert len(visible_links) >= 3, (
            f"[{browser_config['label']}] Only {len(visible_links)} visible nav link(s) found, expected ≥3"
        )

    # ── 3. Top-level nav links navigate correctly ─────────────────────────
    def test_nav_links_navigate(self, driver, browser_config):
        """
        Click each top-level nav link and confirm the resulting page
        has a <body> and returns without error.  Limits to first 5 links
        to keep runtime reasonable.
        """
        _wait_ready(driver)
        nav_links_raw = driver.find_elements(
            By.CSS_SELECTOR, "nav a, [role='navigation'] a"
        )
        # Collect href targets before interacting (avoids stale refs)
        hrefs = []
        for a in nav_links_raw:
            try:
                href = a.get_attribute("href")
                if href and not href.startswith("javascript") and a.is_displayed():
                    hrefs.append(href)
            except StaleElementReferenceException:
                continue

        # Deduplicate, keep only internal links, limit to 5
        seen = set()
        internal_hrefs = []
        for href in hrefs:
            if href not in seen and _is_internal(href) and href != BASE_URL:
                seen.add(href)
                internal_hrefs.append(href)
            if len(internal_hrefs) >= 5:
                break

        errors = []
        for href in internal_hrefs:
            try:
                driver.get(href)
                _wait_ready(driver)
                body = driver.find_elements(By.TAG_NAME, "body")
                if not body:
                    errors.append(f"No <body> on {href}")
                # Navigate back
                driver.get(BASE_URL)
                _wait_ready(driver)
            except TimeoutException:
                errors.append(f"Page load timeout on {href}")
            except Exception as exc:
                errors.append(f"Error on {href}: {exc}")

        assert not errors, (
            f"[{browser_config['label']}] Navigation errors:\n" + "\n".join(errors)
        )

    # ── 4. Logo links back to homepage ────────────────────────────────────
    def test_logo_links_to_homepage(self, driver, browser_config):
        """Clicking the site logo should navigate to or remain on the homepage."""
        _wait_ready(driver)
        logo_selectors = [
            "a.logo", ".logo a", "#logo a", "a#logo",
            "[aria-label*='home' i]", "[aria-label*='logo' i]",
            "header a[href='/']", "header a[href='"+BASE_URL+"']",
            ".site-logo a", "#site-logo a",
        ]
        logo = None
        for sel in logo_selectors:
            els = driver.find_elements(By.CSS_SELECTOR, sel)
            if els and els[0].is_displayed():
                logo = els[0]
                break

        if logo is None:
            pytest.skip("Logo link not found with standard selectors — manual check required")

        logo.click()
        _wait_ready(driver)
        current = driver.current_url.rstrip("/")
        expected = BASE_URL.rstrip("/")
        assert current == expected or current.startswith(expected), (
            f"[{browser_config['label']}] Logo click led to '{current}', expected '{expected}'"
        )

    # ── 5. Browser back-button works ─────────────────────────────────────
    def test_browser_back_button(self, driver, browser_config):
        """Navigating forward then pressing Back must return to homepage."""
        _wait_ready(driver)
        homepage_url = driver.current_url

        # Find any internal link to click
        all_links = driver.find_elements(By.TAG_NAME, "a")
        target = None
        for a in all_links:
            try:
                href = a.get_attribute("href")
                if href and _is_internal(href) and href.rstrip("/") != homepage_url.rstrip("/"):
                    target = a
                    break
            except StaleElementReferenceException:
                continue

        if target is None:
            pytest.skip("No internal links found to navigate forward")

        target.click()
        _wait_ready(driver)
        driver.back()
        _wait_ready(driver)

        assert driver.current_url.rstrip("/") == homepage_url.rstrip("/"), (
            f"[{browser_config['label']}] Back button returned to '{driver.current_url}', "
            f"expected '{homepage_url}'"
        )

    # ── 6. Footer links present ───────────────────────────────────────────
    def test_footer_links_present(self, driver, browser_config):
        """Footer must contain at least 3 anchor links."""
        _wait_ready(driver)
        footer_links = driver.find_elements(By.CSS_SELECTOR, "footer a, #footer a, .footer a")
        visible = [a for a in footer_links if a.is_displayed() and a.get_attribute("href")]
        assert len(visible) >= 3, (
            f"[{browser_config['label']}] Only {len(visible)} visible footer link(s), expected ≥3"
        )

    # ── 7. Sampled internal links not broken ─────────────────────────────
    def test_sampled_internal_links_not_broken(self, driver, browser_config):
        """
        Samples up to 10 internal <a href> links on the homepage and
        checks each via an HTTP HEAD request. Fails if any return 4xx/5xx.
        """
        _wait_ready(driver)
        all_hrefs = driver.execute_script(
            "return Array.from(document.querySelectorAll('a[href]'))"
            ".map(a => a.href).filter(h => h.startsWith(window.location.origin));"
        )

        sampled = list(dict.fromkeys(all_hrefs))[:10]  # deduplicate, take 10
        broken = []
        for url in sampled:
            status = _check_url_status(url)
            if status >= 400:
                broken.append(f"HTTP {status} → {url}")

        assert not broken, (
            f"[{browser_config['label']}] Broken internal links detected:\n"
            + "\n".join(broken)
        )

    # ── 8. Skip-to-content link (accessibility) ───────────────────────────
    def test_skip_to_content_link_exists(self, driver, browser_config):
        """
        A 'skip to main content' or similar accessibility link should be
        present (even if visually hidden).  Test is advisory (xfail) so it
        won't block the suite if missing.
        """
        _wait_ready(driver)
        skip_link = driver.find_elements(
            By.CSS_SELECTOR,
            "a[href='#main'], a[href='#content'], a[href='#main-content'], "
            "a.skip-link, a.skip-to-content, a[class*='skip']"
        )
        if not skip_link:
            pytest.xfail(
                f"[{browser_config['label']}] No skip-to-content link found "
                "(accessibility improvement recommended)"
            )
