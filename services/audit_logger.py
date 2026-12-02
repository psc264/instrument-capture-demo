from config import AUDIT_LOG_FILE
from datetime import datetime

LOG_FILE = AUDIT_LOG_FILE

def write_log(event, details=""):
    timestamp = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )
    line = (
        f"{timestamp} | "
        f"{event} | "
        f"{details}\n"
    )
    with open(
        LOG_FILE,
        "a",
        encoding="utf-8"
    ) as f:

        f.write(line)