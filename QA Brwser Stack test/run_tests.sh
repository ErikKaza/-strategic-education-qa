#!/usr/bin/env bash
# =============================================================================
# run_tests.sh — Strategic Education QA Automation Runner
# =============================================================================
# Usage:
#   ./run_tests.sh                   # Run all tests on all browsers
#   ./run_tests.sh -k macos          # Run only macOS browser configs
#   ./run_tests.sh -k android        # Run only Android configs
#   ./run_tests.sh -k "chrome"       # Run only Chrome sessions
#   ./run_tests.sh -k "safari"       # Run only Safari sessions
#   ./run_tests.sh -k "firefox"      # Run only Firefox sessions
#   ./run_tests.sh -k "macos15"      # Run only macOS 15 configs
#   ./run_tests.sh tests/test_page_load.py  # Run one suite only
# =============================================================================

set -euo pipefail

# ── 0. Load .env file if present ─────────────────────────────────────────────
if [[ -f ".env" ]]; then
  set -a
  source .env
  set +a
fi

# ── 1. Verify credentials are set ────────────────────────────────────────────
if [[ -z "${BROWSERSTACK_USERNAME:-}" || -z "${BROWSERSTACK_ACCESS_KEY:-}" ]]; then
  echo ""
  echo "ERROR: BrowserStack credentials not set."
  echo ""
  echo "  export BROWSERSTACK_USERNAME='your_username'"
  echo "  export BROWSERSTACK_ACCESS_KEY='your_access_key'"
  echo ""
  echo "  Or create a .env file with these variables."
  exit 1
fi

echo "============================================================"
echo "  Strategic Education QA — BrowserStack Cross-Browser Suite"
echo "============================================================"
echo "  Username : ${BROWSERSTACK_USERNAME}"
echo "  Target   : https://www.strategiceducation.com/"
echo "  Started  : $(date)"
echo "============================================================"

# ── 2. Install dependencies if needed ────────────────────────────────────────
if ! python -c "import selenium" &>/dev/null 2>&1; then
  echo "[setup] Installing Python dependencies..."
  pip install -r requirements.txt --quiet
fi

# ── 3. Create reports directory ───────────────────────────────────────────────
mkdir -p reports

# ── 4. Build pytest command ───────────────────────────────────────────────────
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
REPORT_FILE="reports/report_${TIMESTAMP}.html"

PYTEST_ARGS=(
  --html="${REPORT_FILE}"
  --self-contained-html
  --timeout=120
  -v
  --tb=short
  -n 1             # 1 session at a time (safe for free/starter BrowserStack plans)
)

# Pass any extra arguments from CLI (e.g. -k filter, specific test file)
PYTEST_ARGS+=("$@")

# Default to running all tests if no specific path given
if [[ "$#" -eq 0 ]]; then
  PYTEST_ARGS+=("tests/")
fi

# ── 5. Run tests ──────────────────────────────────────────────────────────────
echo ""
echo "[run] pytest ${PYTEST_ARGS[*]}"
echo ""
python -m pytest "${PYTEST_ARGS[@]}"
EXIT_CODE=$?

# ── 6. Summary ────────────────────────────────────────────────────────────────
echo ""
echo "============================================================"
echo "  Test run complete."
echo "  HTML Report: ${REPORT_FILE}"
echo "  BrowserStack Dashboard: https://automate.browserstack.com"
echo "  Exit code: ${EXIT_CODE}"
echo "============================================================"

exit "${EXIT_CODE}"
