from services.audit_logger import write_log
from config import DB_FILE, SYNC_INTERVAL_SECONDS
import sqlite3
import time

write_log("SYNC_START", "Simulated Sync Service Started")
print("Simulated Sync Service Started")

while True:
    conn = sqlite3.connect(DB_FILE)
    rows = conn.execute("""
        SELECT id
        FROM instrument_results
        WHERE pending_upload = 1
        ORDER BY id
        LIMIT 2
    """).fetchall()

    if rows:

        write_log("SYNC_CYCLE", f"Processing {len(rows)} pending record(s)")
        
        ids = [row[0] for row in rows]
        print(
            f"Uploading {len(ids)} records..."
        )
        for record_id in ids:
            conn.execute("""
                UPDATE instrument_results
                SET
                    pending_upload = 0,
                    uploaded_timestamp = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (record_id,))
            write_log("RECORD_SYNCED", f"RecordID={record_id}")
        conn.commit()

    conn.close()
    time.sleep(SYNC_INTERVAL_SECONDS)