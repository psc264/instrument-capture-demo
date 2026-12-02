from services.audit_logger import write_log
from config import HOST, PORT, SIMULATOR_INTERVAL_SECONDS
from datetime import datetime
import socket
import random
import time

sample_number = 1000

write_log("SIMULATOR_START", "Simulator Started")
print("Instrument Simulator Started")

while True:
    sample_number += 1
    status = random.choices(
        ["PASS", "WARN", "FAIL"],
        weights=[70, 15, 15],
        k=1
    )[0]

    if status == "PASS":
        result = round(random.uniform(0.010, 0.200), 3)
    elif status == "WARN":
        result = round(random.uniform(0.200, 0.500), 3)
    else:
        result = round(random.uniform(0.500, 1.200), 3)

    report = f"""
=================================
ABC INSTRUMENT 123
Date: {datetime.now():%Y-%m-%d %H:%M:%S}
Method: xyz method

Sample: {sample_number}
Result: {result}

Status: {status}
=================================
"""

    try:
        client = socket.socket(
            socket.AF_INET,
            socket.SOCK_STREAM
        )
        client.connect(
            (HOST, PORT)
        )
        client.send(
            report.encode("utf-8")
        )
        client.close()
        write_log("SEND_REPORT", f"Sent Sample={sample_number} Status={status}")
        print(
            f"Sent Sample={sample_number} "
            f"Status={status}"
        )

    except Exception as ex:
        write_log("SEND_REPORT_ERROR", f"Failed to send Sample={sample_number} Status={status}: {ex}")
        print(f"Send failed: {ex}")

    time.sleep(SIMULATOR_INTERVAL_SECONDS)