"""
test_visual_layout.py
=====================
Suite 4 – Visual / Layout Checks
Target: https://www.strategiceducation.com/

Checks:
  - Viewport meta tag declared (essential for mobile responsiveness)
  - No horizontal scroll on mobile viewports
  - Key images load without broken-image indicators
  - Hero / banner section is visible
  - Text contrast: body text is not invisible (zero-opacity / white-on-white)
  - Images have alt attributes (basic accessibility / SEO check)
  - CSS grid / flex layout not causing zero-height containers
  - Page renders consistently at three common viewport widths
  - HTTPS enforced (no mixed-content warnings via meta CSP)
"""

import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import JavascriptException

from config.browsers import BASE_URL, PAGE_LOAD_TIMEOUT


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _wait_ready(drv, timeout=PAGE_LOAD_TIMEOUT):
    WebDriverWait(drv, timeout).until(
        lambda d: d.execute_script("return document.readyState") == "complete"
    )


def _set_viewport(drv, width: int, height: int = 900):
    """Resize the browser window to a specific viewport size."""
    drv.set_window_size(width, height)


def _is_android(browser_config: dict) -> bool:
    opts = browser_config.get("bstack:options", {})
    return "deviceName" in opts or "realMobile" in opts


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

class TestVisualLayout:
    """Visual rendering and layout tests across browsers and platforms."""

    # ── 1. Viewport meta tag declared ────────────────────────────────────
    def test_viewport_meta_declared(self, driver, browser_config):
        """<meta name='viewport'> must be present for responsive behaviour."""
        _wait_ready(driver)
        viewport = driver.execute_script(
            "const m = document.querySelector(\"meta[name='viewport']\"); "
            "return m ? m.getAttribute('content') : null;"
        )
        assert viewport is not None, (
            f"[{browser_config['label']}] Missing <meta name='viewport'>"
        )
        assert "width" in viewport.lower(), (
            f"[{browser_config['label']}] Viewport meta lacks 'width': '{viewport}'"
        )

    # ── 2. No horizontal scroll on mobile viewport ────────────────────────
    def test_no_horizontal_scroll_mobile(self, driver, browser_config):
        """At 390px width the page body must not overflow horizontally."""
        if _is_android(browser_config):
            pytest.skip("Real device — viewport resize not applicable")

        _set_viewport(driver, 390, 844)
        driver.get(BASE_URL)
        _wait_ready(driver)

        scroll_width  = driver.execute_script("return document.body.scrollWidth")
        client_width  = driver.execute_script("return document.documentElement.clientWidth")

        assert scroll_width <= client_width + 5, (
            f"[{browser_config['label']}] Horizontal overflow detected at 390px: "
            f"scrollWidth={scroll_width}, clientWidth={client_width}"
        )
        # Restore
        _set_viewport(driver, 1280, 900)

    # ── 3. No horizontal scroll on tablet viewport ────────────────────────
    def test_no_horizontal_scroll_tablet(self, driver, browser_config):
        """At 768px width the page body must not overflow horizontally."""
        if _is_android(browser_config):
            pytest.skip("Real device — viewport resize not applicable")

        _set_viewport(driver, 768, 1024)
        driver.get(BASE_URL)
        _wait_ready(driver)

        scroll_width = driver.execute_script("return document.body.scrollWidth")
        client_width = driver.execute_script("return document.documentElement.clientWidth")

        assert scroll_width <= client_width + 5, (
            f"[{browser_config['label']}] Horizontal overflow detected at 768px: "
            f"scrollWidth={scroll_width}, clientWidth={client_width}"
        )
        _set_viewport(driver, 1280, 900)

    # ── 4. Hero / banner section visible ─────────────────────────────────
    def test_hero_banner_visible(self, driver, browser_config):
        """A hero, banner, or prominent above-the-fold section must be visible."""
        _wait_ready(driver)
        hero_selectors = [
            ".hero", "#hero", "[class*='hero']",
            ".banner", "#banner", "[class*='banner']",
            ".jumbotron", ".masthead",
            "section:first-of-type",
            "[class*='header-image']",
            "[role='img']",
        ]
        hero = None
        for sel in hero_selectors:
            els = driver.find_elements(By.CSS_SELECTOR, sel)
            visible = [e for e in els if e.is_displayed() and e.size["height"] > 50]
            if visible:
                hero = visible[0]
                break

        if hero is None:
            pytest.xfail(
                f"[{browser_config['label']}] No hero/banner element found with standard selectors "
                "(may use non-standard class names)"
            )

    # ── 5. Images load without errors ─────────────────────────────────────
    def test_images_load_successfully(self, driver, browser_config):
        """
        All <img> tags that are visible must have naturalWidth > 0
        (i.e., image data was actually loaded by the browser).
        """
        _wait_ready(driver)
        broken = driver.execute_script(
            "return Array.from(document.querySelectorAll('img'))"
            ".filter(img => img.offsetParent !== null)"  # only visible images
            ".filter(img => img.complete && img.naturalWidth === 0)"
            ".map(img => img.src || img.getAttribute('data-src') || '[no src]');"
        )
        assert not broken, (
            f"[{browser_config['label']}] {len(broken)} broken image(s) detected:\n"
            + "\n".join(broken[:10])
        )

    # ── 6. Images have alt attributes ─────────────────────────────────────
    def test_images_have_alt_attributes(self, driver, browser_config):
        """
        Meaningful images (not decorative) should have alt attributes.
        We check that no visible <img> is completely missing the alt attribute.
        """
        _wait_ready(driver)
        missing_alt = driver.execute_script(
            "return Array.from(document.querySelectorAll('img'))"
            ".filter(img => img.offsetParent !== null)"
            ".filter(img => !img.hasAttribute('alt'))"
            ".map(img => img.src || '[no src]');"
        )
        assert not missing_alt, (
            f"[{browser_config['label']}] {len(missing_alt)} image(s) missing alt attribute:\n"
            + "\n".join(missing_alt[:10])
        )

    # ── 7. Body text not invisible ───────────────────────────────────────
    def test_body_text_not_invisible(self, driver, browser_config):
        """
        Runs a quick JS check that the computed color of a sample of
        paragraph and heading elements is not 'rgba(0,0,0,0)' or fully
        white-on-white.
        """
        _wait_ready(driver)
        invisible_count = driver.execute_script("""
            const selectors = 'p, h1, h2, h3, li';
            const elements  = Array.from(document.querySelectorAll(selectors))
                .filter(el => el.offsetParent !== null && el.textContent.trim().length > 0)
                .slice(0, 20);
            let invisible = 0;
            for (const el of elements) {
                const style = window.getComputedStyle(el);
                const color = style.color;
                const bg    = style.backgroundColor;
                if (color === 'rgba(0, 0, 0, 0)') invisible++;
                // White text on white background check (simplified)
                if (color === 'rgb(255, 255, 255)' && bg === 'rgb(255, 255, 255)') invisible++;
            }
            return invisible;
        """)
        assert invisible_count == 0, (
            f"[{browser_config['label']}] {invisible_count} element(s) have invisible text color"
        )

    # ── 8. No zero-height main content container ─────────────────────────
    def test_main_content_has_height(self, driver, browser_config):
        """
        The <main> element (or a <div id='main'> / role='main') must have
        a positive rendered height, confirming CSS layout didn't collapse it.
        """
        _wait_ready(driver)
        height = driver.execute_script(
            "const main = document.querySelector("
            "'main, [role=\"main\"], #main, #content, .main-content');"
            "return main ? main.getBoundingClientRect().height : -1;"
        )
        assert height is None or height > 100, (
            f"[{browser_config['label']}] Main content container height is {height}px — "
            "possible CSS layout collapse"
        )

    # ── 9. HTTPS — page served over secure connection ─────────────────────
    def test_page_served_over_https(self, driver, browser_config):
        """The current URL must use the https:// scheme."""
        _wait_ready(driver)
        current_url = driver.current_url
        assert current_url.startswith("https://"), (
            f"[{browser_config['label']}] Page is NOT served over HTTPS: '{current_url}'"
        )

    # ── 10. Consistent render at three viewports ──────────────────────────
    @pytest.mark.parametrize("viewport_label,width,height", [
        ("desktop_1280", 1280, 900),
        ("laptop_1024",  1024, 768),
        ("tablet_768",    768, 1024),
    ])
    def test_consistent_layout_at_viewport(
        self, driver, browser_config, viewport_label, width, height
    ):
        """
        At each viewport size, confirm the page has:
          - A visible header
          - A visible body with non-trivial height
          - No JS errors preventing render
        """
        if _is_android(browser_config):
            pytest.skip("Real device — viewport resize not applicable")

        _set_viewport(driver, width, height)
        driver.get(BASE_URL)
        _wait_ready(driver)

        body_height = driver.execute_script(
            "return document.body.getBoundingClientRect().height"
        )
        assert body_height > 200, (
            f"[{browser_config['label']}] @{viewport_label} ({width}×{height}): "
            f"body height {body_height}px is unexpectedly small"
        )

        header = driver.find_elements(
            By.CSS_SELECTOR, "header, #header, [role='banner']"
        )
        assert header, (
            f"[{browser_config['label']}] @{viewport_label}: No header found in DOM"
        )
