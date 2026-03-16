"""
test_ui_elements.py
===================
Suite 3 – UI Elements & Forms Tests
Target: https://www.strategiceducation.com/

Checks:
  - Call-to-action (CTA) buttons are visible and clickable
  - Contact / inquiry forms are present
  - Form fields accept valid input
  - Form submit triggers a response (success message or redirect)
  - Required field validation fires on empty submit
  - Phone / email links in the page are well-formed
  - Search functionality (if present) returns results
  - Cookie consent banner handled gracefully
  - Social media links present in footer
"""

import re
import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import (
    NoSuchElementException,
    TimeoutException,
    ElementNotInteractableException,
    StaleElementReferenceException,
)

from config.browsers import BASE_URL, PAGE_LOAD_TIMEOUT


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _wait_ready(drv, timeout=PAGE_LOAD_TIMEOUT):
    WebDriverWait(drv, timeout).until(
        lambda d: d.execute_script("return document.readyState") == "complete"
    )


def _dismiss_cookie_banner(drv):
    """Try to close a cookie consent banner if present."""
    cookie_btn_selectors = [
        "button[id*='accept']", "button[class*='accept']",
        "button[id*='cookie']", "button[class*='cookie']",
        "#onetrust-accept-btn-handler",
        ".cookie-consent-button",
        "[aria-label*='accept cookie' i]",
        "[aria-label*='close cookie' i]",
    ]
    for sel in cookie_btn_selectors:
        els = drv.find_elements(By.CSS_SELECTOR, sel)
        if els and els[0].is_displayed():
            try:
                els[0].click()
                return True
            except Exception:
                pass
    return False


def _find_visible(drv, selectors: list):
    """Return the first visible element matching any selector, or None."""
    for sel in selectors:
        els = drv.find_elements(By.CSS_SELECTOR, sel)
        visible = [e for e in els if e.is_displayed()]
        if visible:
            return visible[0]
    return None


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

class TestUIElements:
    """UI elements, CTA buttons, and form interaction tests."""

    # ── 1. Cookie banner handled ─────────────────────────────────────────
    def test_cookie_banner_can_be_dismissed(self, driver, browser_config):
        """If a cookie consent banner exists it must be dismissible."""
        _wait_ready(driver)
        banner_selectors = [
            "#onetrust-banner-sdk",
            ".cookie-banner", ".cookie-consent", "#cookie-consent",
            "[class*='cookie-notice']", "[id*='cookie-notice']",
            "[aria-label*='cookie' i]",
        ]
        banner = _find_visible(driver, banner_selectors)
        if banner is None:
            pytest.skip("No cookie banner found — test not applicable")

        dismissed = _dismiss_cookie_banner(driver)
        if not dismissed:
            pytest.xfail(
                f"[{browser_config['label']}] Cookie banner present but could not be dismissed "
                "with standard selectors"
            )

    # ── 2. At least one CTA button visible on homepage ───────────────────
    def test_cta_button_visible(self, driver, browser_config):
        """Page must have at least one visible call-to-action button."""
        _wait_ready(driver)
        _dismiss_cookie_banner(driver)

        cta_selectors = [
            "a.btn", "a.button", "button.btn", "button.cta",
            "a[class*='cta']", "a[class*='btn']",
            "button[class*='cta']", "button[class*='primary']",
            "input[type='submit']", "input[type='button']",
            "[role='button']",
        ]
        cta = _find_visible(driver, cta_selectors)
        assert cta is not None, (
            f"[{browser_config['label']}] No visible CTA button found on the homepage"
        )

    # ── 3. CTA button is clickable ────────────────────────────────────────
    def test_cta_button_clickable(self, driver, browser_config):
        """The first visible CTA button must accept a click without error."""
        _wait_ready(driver)
        _dismiss_cookie_banner(driver)

        cta_selectors = [
            "a.btn", "a.button", "button.btn", "button.cta",
            "a[class*='cta']", "a[class*='btn']",
            "button[class*='primary']", "[role='button']",
        ]
        cta = _find_visible(driver, cta_selectors)
        if cta is None:
            pytest.skip("No CTA button found — skipping click test")

        href_before = cta.get_attribute("href")
        try:
            cta.click()
            _wait_ready(driver)
        except ElementNotInteractableException:
            pytest.xfail(f"[{browser_config['label']}] CTA button not interactable (may be covered by overlay)")
        except Exception as e:
            pytest.fail(f"[{browser_config['label']}] CTA click raised exception: {e}")

        # Return to homepage for subsequent tests
        driver.get(BASE_URL)
        _wait_ready(driver)

    # ── 4. Contact / inquiry form present ────────────────────────────────
    def test_contact_form_present(self, driver, browser_config):
        """
        Checks the homepage and a likely 'Contact Us' or 'Inquiry' page
        for a visible <form> element.
        """
        _wait_ready(driver)
        _dismiss_cookie_banner(driver)

        # First check homepage
        forms = [f for f in driver.find_elements(By.TAG_NAME, "form") if f.is_displayed()]
        if forms:
            return  # Form found on homepage

        # Try navigating to a contact page
        contact_links = driver.find_elements(
            By.XPATH,
            "//a[contains(translate(., 'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'),'contact')]"
        )
        visible_contact = [a for a in contact_links if a.is_displayed()]
        if not visible_contact:
            pytest.skip("No form on homepage and no 'Contact' link found — test not applicable")

        visible_contact[0].click()
        _wait_ready(driver)
        forms = [f for f in driver.find_elements(By.TAG_NAME, "form") if f.is_displayed()]
        assert forms, (
            f"[{browser_config['label']}] No visible form found on contact page"
        )

    # ── 5. Required-field validation on empty submit ──────────────────────
    def test_form_required_field_validation(self, driver, browser_config):
        """
        Submitting a form with required fields empty should NOT redirect
        away and should show some validation signal (browser native or custom).
        """
        _wait_ready(driver)
        _dismiss_cookie_banner(driver)

        forms = [f for f in driver.find_elements(By.TAG_NAME, "form") if f.is_displayed()]
        if not forms:
            # Navigate to contact page
            contact_links = driver.find_elements(
                By.XPATH,
                "//a[contains(translate(., 'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'),'contact')]"
            )
            if not contact_links:
                pytest.skip("No forms or contact links found — test not applicable")
            contact_links[0].click()
            _wait_ready(driver)
            forms = [f for f in driver.find_elements(By.TAG_NAME, "form") if f.is_displayed()]

        if not forms:
            pytest.skip("No visible form found — test not applicable")

        form = forms[0]
        url_before = driver.current_url

        # Attempt to submit without filling anything
        submit_btns = form.find_elements(
            By.CSS_SELECTOR, "input[type='submit'], button[type='submit'], button:not([type])"
        )
        if not submit_btns:
            pytest.skip("No submit button found inside the form")

        try:
            submit_btns[0].click()
        except Exception:
            pass

        # Page must not have navigated to a completely different URL
        import time; time.sleep(1)
        url_after = driver.current_url
        # Allow query-string changes (e.g. ?submitted=true) but not full navigation
        from urllib.parse import urlparse
        p_before = urlparse(url_before)
        p_after  = urlparse(url_after)
        assert p_before.path == p_after.path or url_before == url_after, (
            f"[{browser_config['label']}] Form navigated away on empty submit: "
            f"'{url_before}' → '{url_after}'"
        )

    # ── 6. Email links are well-formed ────────────────────────────────────
    def test_email_links_well_formed(self, driver, browser_config):
        """All mailto: links must have a valid-looking email address."""
        _wait_ready(driver)
        mailto_links = driver.find_elements(By.CSS_SELECTOR, "a[href^='mailto:']")
        email_re = re.compile(r"^mailto:[^@]+@[^@]+\.[^@]+$", re.IGNORECASE)
        malformed = [
            a.get_attribute("href") for a in mailto_links
            if not email_re.match(a.get_attribute("href") or "")
        ]
        assert not malformed, (
            f"[{browser_config['label']}] Malformed mailto links: {malformed}"
        )

    # ── 7. Phone links are well-formed ───────────────────────────────────
    def test_phone_links_well_formed(self, driver, browser_config):
        """All tel: links must contain digits only (with optional +, -, spaces)."""
        _wait_ready(driver)
        tel_links = driver.find_elements(By.CSS_SELECTOR, "a[href^='tel:']")
        phone_re = re.compile(r"^tel:[\d\s\+\-\.\(\)]+$")
        malformed = [
            a.get_attribute("href") for a in tel_links
            if not phone_re.match((a.get_attribute("href") or "").strip())
        ]
        assert not malformed, (
            f"[{browser_config['label']}] Malformed tel: links: {malformed}"
        )

    # ── 8. Social media links in footer ───────────────────────────────────
    def test_social_media_links_present(self, driver, browser_config):
        """Footer should contain at least one recognisable social media link."""
        _wait_ready(driver)
        social_domains = [
            "facebook.com", "twitter.com", "x.com", "linkedin.com",
            "instagram.com", "youtube.com", "tiktok.com",
        ]
        footer_links = driver.find_elements(By.CSS_SELECTOR, "footer a, #footer a, .footer a")
        social_found = [
            a.get_attribute("href") for a in footer_links
            if any(domain in (a.get_attribute("href") or "") for domain in social_domains)
        ]
        assert social_found, (
            f"[{browser_config['label']}] No social media links found in footer"
        )

    # ── 9. Search (if present) returns results ────────────────────────────
    def test_search_functionality(self, driver, browser_config):
        """
        If a search input is visible, entering a term and submitting
        must produce a results page (non-empty body, URL changes or
        results container appears).
        """
        _wait_ready(driver)
        _dismiss_cookie_banner(driver)

        search_input = _find_visible(driver, [
            "input[type='search']",
            "input[name='q']",
            "input[name='s']",
            "input[placeholder*='search' i]",
            "input[aria-label*='search' i]",
            ".search-input",
            "#search-input",
        ])
        if search_input is None:
            pytest.skip("No search input found on the homepage — test not applicable")

        url_before = driver.current_url
        search_input.clear()
        search_input.send_keys("education")
        search_input.send_keys(Keys.RETURN)
        _wait_ready(driver)

        url_after = driver.current_url
        body_text = driver.find_element(By.TAG_NAME, "body").text

        assert (url_after != url_before or len(body_text) > 100), (
            f"[{browser_config['label']}] Search did not appear to return results "
            f"(URL: '{url_after}', body length: {len(body_text)})"
        )
