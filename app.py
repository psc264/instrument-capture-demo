from config import DB_FILE, DASHBOARD_HOST, DASHBOARD_PORT, TEMPLATES_DIR, SERVICES_DIR
from flask import Flask, render_template, redirect, url_for, jsonify
import sqlite3
import subprocess
import sys
import os

app = Flask(
    __name__,
    template_folder=str(TEMPLATES_DIR)
)

receiver_process = None
simulator_process = None
sync_process = None

def initialize_database():
    db_exists = os.path.exists(DB_FILE)
    conn = sqlite3.connect(DB_FILE)
    conn.execute(
        """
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
    if not db_exists:
        print(
            f"Created new database: {DB_FILE}"
        )
    return conn

def get_db_connection():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

@app.route("/dashboard_data")
def dashboard_data():
    conn = get_db_connection()
    total = conn.execute(
        "SELECT COUNT(*) FROM instrument_results"
    ).fetchone()[0]
    pending = conn.execute(
        """
        SELECT COUNT(*)
        FROM instrument_results
        WHERE pending_upload=1
        """).fetchone()[0]
    uploaded = conn.execute(
        """
        SELECT COUNT(*)
        FROM instrument_results
        WHERE pending_upload=0
        """).fetchone()[0]
    last_received = conn.execute(
        """
        SELECT MAX(created_utc)
        FROM instrument_results
        """).fetchone()[0]
    last_uploaded = conn.execute(
        """
        SELECT MAX(uploaded_timestamp)
        FROM instrument_results
        WHERE uploaded_timestamp IS NOT NULL
        """).fetchone()[0]
    
    conn.close()
    return jsonify({
        "total": total,
        "pending": pending,
        "uploaded": uploaded,
        "last_received": last_received,
        "last_uploaded": last_uploaded
    })


@app.route("/queue_data")
def queue_data():
    conn = get_db_connection()
    rows = conn.execute(
        """
        SELECT
            id,
            sample_number,
            method,
            result,
            status,
            created_utc
        FROM instrument_results
        WHERE pending_upload = 1
        ORDER BY id DESC
        LIMIT 50
        """).fetchall()
    conn.close()
    return jsonify([
        dict(row)
        for row in rows
    ])


@app.route("/database_data")
def database_data():
    conn = get_db_connection()
    rows = conn.execute("""
        SELECT
            id,
            sample_number,
            method,
            result,
            status,
            pending_upload,
            created_utc,
            report_hash,
            uploaded_timestamp
        FROM instrument_results
        ORDER BY id DESC
        LIMIT 100
    """).fetchall()
    conn.close()
    return jsonify([
        dict(row)
        for row in rows
    ])


@app.route("/")
def dashboard():
    conn = get_db_connection()
    uploaded = conn.execute(
        """
        SELECT COUNT(*)
        FROM instrument_results
        WHERE pending_upload = 0
        """).fetchone()[0]
    total = conn.execute(
        "SELECT COUNT(*) FROM instrument_results"
    ).fetchone()[0]
    pending = conn.execute(
        """
        SELECT COUNT(*)
        FROM instrument_results
        WHERE pending_upload=1
        """
    ).fetchone()[0]
    queue = conn.execute(
        """
        SELECT
            id,
            sample_number,
            method,
            result,
            status,
            created_utc
        FROM instrument_results
        WHERE pending_upload=1
        ORDER BY id DESC
        LIMIT 50
        """
    ).fetchall()

    all_results = conn.execute(
        """
        SELECT
            id,
            sample_number,
            method,
            result,
            status,
            pending_upload,
            report_hash,
            uploaded_timestamp,
            created_utc
        FROM instrument_results
        ORDER BY id DESC
        LIMIT 100
    """).fetchall()

    conn.close()

    receiver_running = (
        receiver_process is not None
        and receiver_process.poll() is None
    )

    simulator_running = (
        simulator_process is not None
        and simulator_process.poll() is None
    )

    sync_service_running = (
        sync_process is not None
        and sync_process.poll() is None
    )

    return render_template(
        "dashboard.html",
        total=total,
        pending=pending,
        uploaded=uploaded,
        queue=queue,
        receiver_running=receiver_running,
        simulator_running=simulator_running,
        sync_service_running=sync_service_running,
        all_results=all_results
    )


@app.route("/start_receiver")
def start_receiver():
    global receiver_process
    if (
        receiver_process is None
        or receiver_process.poll() is not None
    ):
        receiver_process = subprocess.Popen(
            [sys.executable, "-m", "services.receiver"]
        )
    return redirect(url_for("dashboard"))


@app.route("/stop_receiver")
def stop_receiver():
    global receiver_process
    if (receiver_process is not None and receiver_process.poll() is None):
        receiver_process.terminate()
        print("Stopping receiver...")
        try:
            receiver_process.wait(timeout=3)
        except:
            receiver_process.kill()
        receiver_process = None
        print("Receiver stopped.")
    return redirect(url_for("dashboard"))


@app.route("/start_simulator")
def start_simulator():
    global simulator_process
    if (simulator_process is None or simulator_process.poll() is not None):
        simulator_process = subprocess.Popen(
            [sys.executable, "-m", "services.fake_instrument"]
        )
    return redirect(url_for("dashboard"))


@app.route("/stop_simulator")
def stop_simulator():
    global simulator_process
    if (simulator_process is not None and simulator_process.poll() is None):
        print("Terminating simulator...")
        simulator_process.terminate()
        try:
            simulator_process.wait(timeout=3)
        except:
            simulator_process.kill()
        simulator_process = None
        print("Simulator stopped.")
    return redirect(url_for("dashboard"))


@app.route("/start_sync_service")
def start_sync_service():
    global sync_process
    if (
        sync_process is None
        or sync_process.poll() is not None
    ):
        sync_process = subprocess.Popen(
            [sys.executable, "-m", "services.fake_sync"]
        )
    return redirect(url_for("dashboard"))


@app.route("/stop_sync_service")
def stop_sync_service():
    global sync_process
    if (sync_process is not None and sync_process.poll() is None):
        print("Terminating sync service...")
        sync_process.terminate()
        try:
            sync_process.wait(timeout=3)
        except:
            sync_process.kill()
        sync_process = None
        print("Sync service stopped.")
    return redirect(url_for("dashboard"))


if __name__ == "__main__":
    initialize_database()
    app.run(
        host=DASHBOARD_HOST,
        port=DASHBOARD_PORT,
        debug=False
    )