"""
BrowserStack Capability Matrix
================================
Target URL : https://www.strategiceducation.com/
Platform coverage:
  • Apple / macOS — last 3 OS versions × Chrome, Safari, Firefox
  • Android        — last 3 OS versions × Chrome, Firefox
"""

# ---------------------------------------------------------------------------
# Base URL
# ---------------------------------------------------------------------------
BASE_URL = "https://www.strategiceducation.com/"

# ---------------------------------------------------------------------------
# Performance thresholds
# ---------------------------------------------------------------------------
PAGE_LOAD_TIMEOUT     = 30   # seconds — WebDriver implicit / page-load timeout
PERFORMANCE_THRESHOLD = 8.0  # seconds — fail if Time-To-Interactive exceeds this
LINK_CHECK_TIMEOUT    = 10   # seconds — HTTP HEAD request timeout for link checks

# ---------------------------------------------------------------------------
# macOS (Apple) — last 3 major releases
# Each entry produces one BrowserStack desktop session.
# ---------------------------------------------------------------------------
MACOS_BROWSERS = [
    # ── macOS 15 Sequoia ────────────────────────────────────────────────────
    {
        "id": "macos15_chrome",
        "label": "macOS 15 Sequoia — Chrome",
        "browserName": "Chrome",
        "browserVersion": "latest",
        "bstack:options": {
            "os": "OS X",
            "osVersion": "Sequoia",
            "sessionName": "macOS 15 Sequoia | Chrome | Strategic Edu",
            "projectName": "StrategicEducation QA",
            "buildName": "SEI-QA-Desktop",
            "networkLogs": True,
            "consoleLogs": "verbose",
            "seleniumVersion": "4.18.1",
        },
    },
    {
        "id": "macos15_safari",
        "label": "macOS 15 Sequoia — Safari",
        "browserName": "Safari",
        "browserVersion": "latest",
        "bstack:options": {
            "os": "OS X",
            "osVersion": "Sequoia",
            "sessionName": "macOS 15 Sequoia | Safari | Strategic Edu",
            "projectName": "StrategicEducation QA",
            "buildName": "SEI-QA-Desktop",
            "networkLogs": True,
            "consoleLogs": "verbose",
            "seleniumVersion": "4.18.1",
        },
    },
    {
        "id": "macos15_firefox",
        "label": "macOS 15 Sequoia — Firefox",
        "browserName": "Firefox",
        "browserVersion": "latest",
        "bstack:options": {
            "os": "OS X",
            "osVersion": "Sequoia",
            "sessionName": "macOS 15 Sequoia | Firefox | Strategic Edu",
            "projectName": "StrategicEducation QA",
            "buildName": "SEI-QA-Desktop",
            "networkLogs": True,
            "consoleLogs": "verbose",
            "seleniumVersion": "4.18.1",
        },
    },

    # ── macOS 14 Sonoma ─────────────────────────────────────────────────────
    {
        "id": "macos14_chrome",
        "label": "macOS 14 Sonoma — Chrome",
        "browserName": "Chrome",
        "browserVersion": "latest",
        "bstack:options": {
            "os": "OS X",
            "osVersion": "Sonoma",
            "sessionName": "macOS 14 Sonoma | Chrome | Strategic Edu",
            "projectName": "StrategicEducation QA",
            "buildName": "SEI-QA-Desktop",
            "networkLogs": True,
            "consoleLogs": "verbose",
            "seleniumVersion": "4.18.1",
        },
    },
    {
        "id": "macos14_safari",
        "label": "macOS 14 Sonoma — Safari",
        "browserName": "Safari",
        "browserVersion": "latest",
        "bstack:options": {
            "os": "OS X",
            "osVersion": "Sonoma",
            "sessionName": "macOS 14 Sonoma | Safari | Strategic Edu",
            "projectName": "StrategicEducation QA",
            "buildName": "SEI-QA-Desktop",
            "networkLogs": True,
            "consoleLogs": "verbose",
            "seleniumVersion": "4.18.1",
        },
    },
    {
        "id": "macos14_firefox",
        "label": "macOS 14 Sonoma — Firefox",
        "browserName": "Firefox",
        "browserVersion": "latest",
        "bstack:options": {
            "os": "OS X",
            "osVersion": "Sonoma",
            "sessionName": "macOS 14 Sonoma | Firefox | Strategic Edu",
            "projectName": "StrategicEducation QA",
            "buildName": "SEI-QA-Desktop",
            "networkLogs": True,
            "consoleLogs": "verbose",
            "seleniumVersion": "4.18.1",
        },
    },

    # ── macOS 13 Ventura ─────────────────────────────────────────────────────
    {
        "id": "macos13_chrome",
        "label": "macOS 13 Ventura — Chrome",
        "browserName": "Chrome",
        "browserVersion": "latest",
        "bstack:options": {
            "os": "OS X",
            "osVersion": "Ventura",
            "sessionName": "macOS 13 Ventura | Chrome | Strategic Edu",
            "projectName": "StrategicEducation QA",
            "buildName": "SEI-QA-Desktop",
            "networkLogs": True,
            "consoleLogs": "verbose",
            "seleniumVersion": "4.18.1",
        },
    },
    {
        "id": "macos13_safari",
        "label": "macOS 13 Ventura — Safari",
        "browserName": "Safari",
        "browserVersion": "latest",
        "bstack:options": {
            "os": "OS X",
            "osVersion": "Ventura",
            "sessionName": "macOS 13 Ventura | Safari | Strategic Edu",
            "projectName": "StrategicEducation QA",
            "buildName": "SEI-QA-Desktop",
            "networkLogs": True,
            "consoleLogs": "verbose",
            "seleniumVersion": "4.18.1",
        },
    },
    {
        "id": "macos13_firefox",
        "label": "macOS 13 Ventura — Firefox",
        "browserName": "Firefox",
        "browserVersion": "latest",
        "bstack:options": {
            "os": "OS X",
            "osVersion": "Ventura",
            "sessionName": "macOS 13 Ventura | Firefox | Strategic Edu",
            "projectName": "StrategicEducation QA",
            "buildName": "SEI-QA-Desktop",
            "networkLogs": True,
            "consoleLogs": "verbose",
            "seleniumVersion": "4.18.1",
        },
    },
]

# ---------------------------------------------------------------------------
# Android — last 3 OS versions
# Safari is an Apple-only browser; Chrome and Firefox are used on Android.
# Each entry produces one BrowserStack real-device session.
# ---------------------------------------------------------------------------
ANDROID_BROWSERS = [
    # ── Android 15 ──────────────────────────────────────────────────────────
    {
        "id": "android15_chrome",
        "label": "Android 15 — Chrome (Samsung Galaxy S25)",
        "browserName": "Chrome",
        "bstack:options": {
            "deviceName": "Samsung Galaxy S25",
            "osVersion": "15.0",
            "realMobile": "true",
            "sessionName": "Android 15 | Chrome | Strategic Edu",
            "projectName": "StrategicEducation QA",
            "buildName": "SEI-QA-Android",
            "networkLogs": True,
            "consoleLogs": "verbose",
        },
    },
    {
        "id": "android15_firefox",
        "label": "Android 15 — Firefox (Samsung Galaxy S25)",
        "browserName": "Firefox",
        "bstack:options": {
            "deviceName": "Samsung Galaxy S25",
            "osVersion": "15.0",
            "realMobile": "true",
            "sessionName": "Android 15 | Firefox | Strategic Edu",
            "projectName": "StrategicEducation QA",
            "buildName": "SEI-QA-Android",
            "networkLogs": True,
            "consoleLogs": "verbose",
        },
    },

    # ── Android 14 ──────────────────────────────────────────────────────────
    {
        "id": "android14_chrome",
        "label": "Android 14 — Chrome (Samsung Galaxy S24)",
        "browserName": "Chrome",
        "bstack:options": {
            "deviceName": "Samsung Galaxy S24",
            "osVersion": "14.0",
            "realMobile": "true",
            "sessionName": "Android 14 | Chrome | Strategic Edu",
            "projectName": "StrategicEducation QA",
            "buildName": "SEI-QA-Android",
            "networkLogs": True,
            "consoleLogs": "verbose",
        },
    },
    {
        "id": "android14_firefox",
        "label": "Android 14 — Firefox (Samsung Galaxy S24)",
        "browserName": "Firefox",
        "bstack:options": {
            "deviceName": "Samsung Galaxy S24",
            "osVersion": "14.0",
            "realMobile": "true",
            "sessionName": "Android 14 | Firefox | Strategic Edu",
            "projectName": "StrategicEducation QA",
            "buildName": "SEI-QA-Android",
            "networkLogs": True,
            "consoleLogs": "verbose",
        },
    },

    # ── Android 13 ──────────────────────────────────────────────────────────
    {
        "id": "android13_chrome",
        "label": "Android 13 — Chrome (Samsung Galaxy S23)",
        "browserName": "Chrome",
        "bstack:options": {
            "deviceName": "Samsung Galaxy S23",
            "osVersion": "13.0",
            "realMobile": "true",
            "sessionName": "Android 13 | Chrome | Strategic Edu",
            "projectName": "StrategicEducation QA",
            "buildName": "SEI-QA-Android",
            "networkLogs": True,
            "consoleLogs": "verbose",
        },
    },
    {
        "id": "android13_firefox",
        "label": "Android 13 — Firefox (Samsung Galaxy S23)",
        "browserName": "Firefox",
        "bstack:options": {
            "deviceName": "Samsung Galaxy S23",
            "osVersion": "13.0",
            "realMobile": "true",
            "sessionName": "Android 13 | Firefox | Strategic Edu",
            "projectName": "StrategicEducation QA",
            "buildName": "SEI-QA-Android",
            "networkLogs": True,
            "consoleLogs": "verbose",
        },
    },
]

# Combined list used by conftest parametrize
ALL_BROWSERS = MACOS_BROWSERS + ANDROID_BROWSERS

# IDs for pytest -k filtering
ALL_BROWSER_IDS = [b["id"] for b in ALL_BROWSERS]
