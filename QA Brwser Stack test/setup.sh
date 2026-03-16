#!/usr/bin/env bash
# =============================================================================
#  setup.sh — One-click setup for Strategic Education QA Suite (macOS)
#  Run this ONCE before running any tests.
# =============================================================================

set -euo pipefail

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo ""
echo -e "${BLUE}============================================================${NC}"
echo -e "${BLUE}  Strategic Education QA — First-Time Setup (macOS)${NC}"
echo -e "${BLUE}============================================================${NC}"
echo ""

# ── STEP 1: Check for Python 3 ───────────────────────────────────────────────
echo -e "${YELLOW}Step 1/5: Checking Python installation...${NC}"

if command -v python3 &>/dev/null; then
    PY_VERSION=$(python3 --version 2>&1)
    echo -e "  ${GREEN}✓ Found: ${PY_VERSION}${NC}"
else
    echo -e "  ${RED}✗ Python 3 not found.${NC}"
    echo ""
    echo "  Please install Python 3 first:"
    echo "  1. Go to https://www.python.org/downloads/"
    echo "  2. Download the macOS installer"
    echo "  3. Run the installer, then re-run this script"
    exit 1
fi

# Check version is >= 3.10
PY_MINOR=$(python3 -c "import sys; print(sys.version_info.minor)")
PY_MAJOR=$(python3 -c "import sys; print(sys.version_info.major)")
if [[ "$PY_MAJOR" -lt 3 ]] || [[ "$PY_MAJOR" -eq 3 && "$PY_MINOR" -lt 10 ]]; then
    echo -e "  ${RED}✗ Python 3.10 or higher is required. You have $(python3 --version).${NC}"
    echo "  Download the latest from: https://www.python.org/downloads/"
    exit 1
fi

# ── STEP 2: Create virtual environment ───────────────────────────────────────
echo ""
echo -e "${YELLOW}Step 2/5: Creating a Python virtual environment...${NC}"

if [[ -d ".venv" ]]; then
    echo -e "  ${GREEN}✓ Virtual environment already exists (.venv) — skipping creation.${NC}"
else
    python3 -m venv .venv
    echo -e "  ${GREEN}✓ Virtual environment created in .venv/${NC}"
fi

# Activate it for the rest of this script
source .venv/bin/activate
echo -e "  ${GREEN}✓ Virtual environment activated.${NC}"

# ── STEP 3: Install Python packages ──────────────────────────────────────────
echo ""
echo -e "${YELLOW}Step 3/5: Installing Python packages (this may take ~1 minute)...${NC}"

pip install --upgrade pip --quiet
pip install -r requirements.txt --quiet

echo -e "  ${GREEN}✓ All packages installed successfully.${NC}"

# ── STEP 4: Set up credentials ───────────────────────────────────────────────
echo ""
echo -e "${YELLOW}Step 4/5: Setting up BrowserStack credentials...${NC}"

if [[ -f ".env" ]]; then
    echo -e "  ${GREEN}✓ .env file already exists — credentials already configured.${NC}"
else
    echo ""
    echo -e "  ${BLUE}You need your BrowserStack Username and Access Key.${NC}"
    echo "  To find them:"
    echo "  1. Log in at https://automate.browserstack.com"
    echo "  2. Click your avatar (top-right) → Account → Settings"
    echo "  3. Copy 'Username' and 'Access Key' from the Automate section"
    echo ""

    # Prompt for credentials
    read -rp "  Enter your BrowserStack USERNAME: " BS_USER
    read -rsp "  Enter your BrowserStack ACCESS KEY (hidden): " BS_KEY
    echo ""

    if [[ -z "$BS_USER" || -z "$BS_KEY" ]]; then
        echo -e "  ${RED}✗ Credentials cannot be empty. Please re-run setup.sh.${NC}"
        exit 1
    fi

    # Write .env file
    cat > .env <<EOF
BROWSERSTACK_USERNAME=${BS_USER}
BROWSERSTACK_ACCESS_KEY=${BS_KEY}
BS_VIDEO=true
BS_DEBUG=true
EOF

    echo -e "  ${GREEN}✓ Credentials saved to .env (this file stays on your computer only).${NC}"
fi

# ── STEP 5: Verify connection to BrowserStack ─────────────────────────────────
echo ""
echo -e "${YELLOW}Step 5/5: Verifying BrowserStack connection...${NC}"

source .env 2>/dev/null || true

HTTP_STATUS=$(curl -s -o /dev/null -w "%{http_code}" \
    -u "${BROWSERSTACK_USERNAME}:${BROWSERSTACK_ACCESS_KEY}" \
    "https://api.browserstack.com/automate/plan.json" 2>/dev/null || echo "000")

if [[ "$HTTP_STATUS" == "200" ]]; then
    # Fetch plan details
    PLAN_INFO=$(curl -s \
        -u "${BROWSERSTACK_USERNAME}:${BROWSERSTACK_ACCESS_KEY}" \
        "https://api.browserstack.com/automate/plan.json" 2>/dev/null || echo "{}")
    PARALLEL=$(echo "$PLAN_INFO" | python3 -c "import sys,json; d=json.load(sys.stdin); print(d.get('parallel_sessions_max_allowed','?'))" 2>/dev/null || echo "?")
    echo -e "  ${GREEN}✓ Connected to BrowserStack! Your plan supports ${PARALLEL} parallel session(s).${NC}"
else
    echo -e "  ${RED}✗ Could not connect to BrowserStack (HTTP ${HTTP_STATUS}).${NC}"
    echo "  Please double-check your Username and Access Key, then re-run setup.sh."
    exit 1
fi

# ── Done ─────────────────────────────────────────────────────────────────────
echo ""
echo -e "${GREEN}============================================================${NC}"
echo -e "${GREEN}  ✅  Setup complete! You're ready to run tests.${NC}"
echo -e "${GREEN}============================================================${NC}"
echo ""
echo "  HOW TO RUN TESTS:"
echo ""
echo -e "  ${BLUE}# Activate the environment first (do this in every new Terminal window):${NC}"
echo "  source .venv/bin/activate"
echo ""
echo -e "  ${BLUE}# Run ALL tests on ALL platforms:${NC}"
echo "  ./run_tests.sh"
echo ""
echo -e "  ${BLUE}# Run only on macOS (faster for a quick check):${NC}"
echo "  ./run_tests.sh -k macos"
echo ""
echo -e "  ${BLUE}# Run only on Android:${NC}"
echo "  ./run_tests.sh -k android"
echo ""
echo -e "  ${BLUE}# Watch live results on BrowserStack:${NC}"
echo "  open https://automate.browserstack.com"
echo ""
