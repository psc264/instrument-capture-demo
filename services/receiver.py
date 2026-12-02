from services.audit_logger import write_log
from config import HOST, PORT, DB_FILE
import socket
import sqlite3
import hashlib
import re

# --------------------------------------------------
# Database Initialization
# --------------------------------------------------

conn = sqlite3.connect(DB_FILE, check_same_thread=False)

conn.execute("""
CREATE TABLE IF NOT EXISTS instrument_results (
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    timestamp TEXT,
    sample_number TEXT,
    method TEXT,
    result REAL,
    status TEXT,

    raw_report TEXT NOT NULL,
    report_hash TEXT NOT NULL,

    pending_upload INTEGER DEFAULT 1,
    uploaded_timestamp DATETIME,

    created_utc DATETIME DEFAULT CURRENT_TIMESTAMP
)
""")

conn.commit()

# --------------------------------------------------
# Socket Server
# --------------------------------------------------

server = socket.socket(
    socket.AF_INET,
    socket.SOCK_STREAM
)

server.setsockopt(
    socket.SOL_SOCKET,
    socket.SO_REUSEADDR,
    1
)

server.bind((HOST, PORT))
server.listen(5)

write_log("RECEIVER_START", f"Listening on {HOST}:{PORT}")
print(f"RECEIVER_START: Listening on {HOST}:{PORT}")

# --------------------------------------------------
# Main Loop
# --------------------------------------------------

while True:
    client, addr = server.accept()

    print(f"\nConnection from {addr}")

    data = client.recv(4096)
    if not data:
        client.close()
        continue
    report = data.decode(
        "utf-8",
        errors="ignore"
    )
    print("\nReceived Report")
    print("-----------------------------------")

    write_log("REPORT_RECEIVED", f"Report received from {addr}")
    print(report)

    timestamp_match = re.search(
        r"Date:\s*(.*)",
        report
    )
    sample_match = re.search(
        r"Sample:\s*(\d+)",
        report
    )
    method_match = re.search(
        r"Method:\s*(.*)",
        report
    )
    result_match = re.search(
        r"Result:\s*([\d\.]+)",
        report
    )
    status_match = re.search(
        r"Status:\s*(.*)",
        report
    )
    if sample_match and result_match:
        timestamp = (
            timestamp_match.group(1).strip()
            if timestamp_match else ""
        )
        sample = sample_match.group(1).strip()
        method = (
            method_match.group(1).strip()
            if method_match else ""
        )
        result = float(
            result_match.group(1)
        )
        status = (
            status_match.group(1).strip()
            if status_match else ""
        )
        report_hash = hashlib.sha256(
            report.encode("utf-8")
        ).hexdigest()
        conn.execute(
            """
            INSERT INTO instrument_results (
                timestamp,
                sample_number,
                method,
                result,
                status,
                raw_report,
                report_hash,
                pending_upload
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                timestamp,
                sample,
                method,
                result,
                status,
                report,
                report_hash,
                1
            )
        )
        conn.commit()
        write_log("DB_INSERT", f"Stored Sample={sample} Result={result} Status={status}")
        print(
            f"Stored Sample={sample} "
            f"Result={result} "
            f"Status={status}"
        )

    else:
        write_log("REPORT_PARSE_ERROR", f"Failed to parse report from {addr}")
        print("Could not parse report")

    client.close()