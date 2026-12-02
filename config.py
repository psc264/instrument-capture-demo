# config.py

from pathlib import Path
import sys

# --------------------------------------------------
# Base Paths
# --------------------------------------------------

if getattr(sys, "frozen", False):
    BASE_DIR = Path(sys.executable).parent
else:
    BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "data"
LOG_DIR = BASE_DIR / "logs"
SERVICES_DIR = BASE_DIR / "services"
TEMPLATES_DIR = BASE_DIR / "templates"

# --------------------------------------------------
# Ensure Required Folders Exist
# --------------------------------------------------
DATA_DIR.mkdir(
    exist_ok=True
)

LOG_DIR.mkdir(
    exist_ok=True
)

# --------------------------------------------------
# Database
# --------------------------------------------------
DB_FILE = DATA_DIR / "instrument_results.db"

# --------------------------------------------------
# Logging
# --------------------------------------------------
AUDIT_LOG_FILE = LOG_DIR / "audit.log"

# --------------------------------------------------
# Network
# --------------------------------------------------
HOST = "127.0.0.1"
PORT = 5001

# --------------------------------------------------
# Dashboard
# --------------------------------------------------
DASHBOARD_HOST = "127.0.0.1"
DASHBOARD_PORT = 5000

# --------------------------------------------------
# Polling
# --------------------------------------------------
SIMULATOR_INTERVAL_SECONDS = 5
SYNC_INTERVAL_SECONDS = 10