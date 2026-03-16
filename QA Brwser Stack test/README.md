# Strategic Education QA Automation Suite

Cross-browser, cross-platform automated tests for **https://www.strategiceducation.com/**
Powered by **Python · pytest · Selenium WebDriver · BrowserStack**

---

## Platform Coverage Matrix

| Platform | OS Version | Chrome | Safari | Firefox |
|---|---|:---:|:---:|:---:|
| **macOS (Apple)** | 15 Sequoia | ✅ | ✅ | ✅ |
| **macOS (Apple)** | 14 Sonoma | ✅ | ✅ | ✅ |
| **macOS (Apple)** | 13 Ventura | ✅ | ✅ | ✅ |
| **Android** | 15.0 (Galaxy S25) | ✅ | — | ✅ |
| **Android** | 14.0 (Galaxy S24) | ✅ | — | ✅ |
| **Android** | 13.0 (Galaxy S23) | ✅ | — | ✅ |

> Safari is an Apple-only browser and is not available on Android.
> Total sessions per full run: **15** (9 macOS + 6 Android)

---

## Test Suites

| File | Suite | # Tests |
|---|---|---|
| `tests/test_page_load.py` | Page Load & Performance | 9 |
| `tests/test_navigation.py` | Navigation & Links | 8 |
| `tests/test_ui_elements.py` | UI Elements & Forms | 9 |
| `tests/test_visual_layout.py` | Visual / Layout | 12 |

Each test runs once per browser/OS combination = up to **570 total test executions** across the full matrix.

---

## Prerequisites

- Python 3.10+
- A BrowserStack Automate account (free trial available at browserstack.com)
- BrowserStack `USERNAME` and `ACCESS_KEY` from your account dashboard

---

## Setup

### 1. Clone / copy the project

```bash
cd strategic_edu_qa
```

### 2. Create a virtual environment

```bash
python -m venv .venv
source .venv/bin/activate        # macOS / Linux
# .venv\Scripts\activate         # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set BrowserStack credentials

**Option A — environment variables (recommended)**
```bash
export BROWSERSTACK_USERNAME="your_username_here"
export BROWSERSTACK_ACCESS_KEY="your_access_key_here"
```

**Option B — .env file**
Create a file named `.env` in the project root:
```
BROWSERSTACK_USERNAME=your_username_here
BROWSERSTACK_ACCESS_KEY=your_access_key_here
```

> **Never commit credentials to source control.**
> The `.env` file is read at runtime by `python-dotenv`.

---

## Running Tests

### Run all tests across all platforms
```bash
./run_tests.sh
```

### Run a specific test suite only
```bash
./run_tests.sh tests/test_page_load.py
./run_tests.sh tests/test_navigation.py
./run_tests.sh tests/test_ui_elements.py
./run_tests.sh tests/test_visual_layout.py
```

### Filter by platform
```bash
./run_tests.sh -k "macos"          # All macOS sessions
./run_tests.sh -k "android"        # All Android sessions
./run_tests.sh -k "macos15"        # macOS 15 only
./run_tests.sh -k "safari"         # Safari browser only
./run_tests.sh -k "chrome"         # Chrome browser only
./run_tests.sh -k "firefox"        # Firefox browser only
```

### Run with pytest directly (more control)
```bash
python -m pytest tests/ -v --timeout=120 -n 4  # 4 parallel workers
python -m pytest tests/test_page_load.py -k "macos14_chrome" -v
```

---

## Optional Environment Variables

| Variable | Default | Description |
|---|---|---|
| `BROWSERSTACK_USERNAME` | *(required)* | BrowserStack username |
| `BROWSERSTACK_ACCESS_KEY` | *(required)* | BrowserStack access key |
| `BS_LOCAL` | `false` | Enable BrowserStack Local tunnel for localhost testing |
| `BS_LOCAL_IDENTIFIER` | `sei_local` | Identifier when multiple tunnels are active |
| `BS_DEBUG` | `true` | Enable extra BrowserStack debug screenshots |
| `BS_VIDEO` | `true` | Record video of each session |

---

## Reports

After each run an HTML report is saved to:

```
reports/report_YYYYMMDD_HHMMSS.html
```

Open it in any browser for a full breakdown of passed / failed / skipped tests.

Live session recordings and logs are always available in your
**[BrowserStack Automate Dashboard](https://automate.browserstack.com)**.

---

## Project Structure

```
strategic_edu_qa/
├── config/
│   ├── __init__.py
│   └── browsers.py          # OS/browser capability matrix
├── tests/
│   ├── __init__.py
│   ├── test_page_load.py    # Suite 1 – Load & Performance
│   ├── test_navigation.py   # Suite 2 – Navigation & Links
│   ├── test_ui_elements.py  # Suite 3 – UI Elements & Forms
│   └── test_visual_layout.py# Suite 4 – Visual / Layout
├── reports/                 # Auto-created; HTML test reports saved here
├── conftest.py              # pytest fixtures & BrowserStack WebDriver setup
├── requirements.txt         # Python dependencies
├── run_tests.sh             # Convenience shell script
└── README.md
```

---

## Troubleshooting

**`selenium.common.exceptions.WebDriverException: Message: Session not created`**
→ Check your `BROWSERSTACK_USERNAME` and `BROWSERSTACK_ACCESS_KEY` are correct.

**Tests timing out on Android**
→ Real Android devices on BrowserStack may need longer timeouts. Increase `PAGE_LOAD_TIMEOUT` in `config/browsers.py`.

**Safari tests failing with WebDriver errors**
→ Ensure your BrowserStack plan includes Safari/macOS sessions.

**`No module named 'selenium'`**
→ Run `pip install -r requirements.txt` inside your virtual environment.

---

## BrowserStack Parallel Limits

BrowserStack's free trial allows **1 parallel session**.
To run all 15 configurations simultaneously, a plan supporting **15 parallel sessions** is needed.
The `run_tests.sh` script uses `pytest-xdist` (`-n auto`) which will auto-limit to your plan's capacity.
