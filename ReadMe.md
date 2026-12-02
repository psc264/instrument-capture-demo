# Instrument Data Capture Demonstration

## Background

This demonstration application showcases an instrument data acquisition workflow built with Python, Flask, and SQLite.

A simulated analytical instrument pushes ASCII-based result data to a receiving workstation, where the data is captured, parsed, and stored in a local SQLite database. Captured records are then processed through a synchronization service that simulates integration with a Laboratory Information Management System (LIMS) or other enterprise data repository.

A real-time dashboard provides visibility into service status, captured records, synchronization activity, and audit trail events throughout the workflow.

---

## Screenshots

### Dashboard Overview

![Dashboard Overview](docs/dashboard-overview.png)

### Pending Upload Queue

![Pending Upload Queue](docs/pending-queue.png)

### Database View

![Database View](docs/database-view.png)

### Audit Log

![Audit Log](docs/audit-log.png)

---

## Components

- Instrument Simulator
- Receiver Service
- SQLite Capture Database
- Simulated Synchronization Service
- Audit Trail
- Real-Time Dashboard

---

## Architecture

```text
Instrument Simulator
        ↓
Receiver Service
        ↓
SQLite Capture Database
        ↓
Synchronization Service
        ↓
Enterprise Database / LIMS (Simulated)
```

---

## Requirements

- Python 3.10+
- Windows 10/11 (tested)
- See `dependencies/requirements.txt`

---

## Installation

Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\activate
```

Install the required dependencies:

```powershell
pip install -r dependencies\requirements.txt
```

---

## Running the Application

Start the dashboard:

```powershell
python app.py
```

Open a browser and navigate to:

http://127.0.0.1:5000

---

## Demonstration Workflow

1. Start the Receiver Service.
2. Start the Instrument Simulator.
3. Observe records being transmitted and stored in SQLite.
4. Start the Synchronization Service.
5. Observe pending records being processed and uploaded.
6. Monitor activity through the dashboard and audit trail.

---

## Project Structure

```text
InstrumentCaptureDemo/

├── app.py
├── config.py
├── README.md
│
├── services/
│   ├── receiver.py
│   ├── fake_instrument.py
│   ├── fake_sync.py
│   ├── audit_logger.py
│   └── __init__.py
│
├── templates/
│   └── dashboard.html
│
├── data/
│
├── logs/
│
└── dependencies/
    └── requirements.txt
```

---

## Technologies Demonstrated

- Python
- Flask
- SQLite
- TCP/IP Socket Communication
- Process Management
- Data Parsing
- Audit Logging
- Real-Time Dashboard Development
- Instrument Integration Concepts
- Data Synchronization Workflows

---

## Learning Objectives

This project was developed to demonstrate common patterns used in laboratory instrument integration systems, including:

- Receiving and processing ASCII-based instrument output
- Parsing and validating analytical results
- Persisting instrument data locally
- Managing synchronization queues
- Tracking system activity through audit logging
- Presenting operational status through a web-based dashboard
- Structuring a Python application into maintainable service components

---

## Notes

This application automatically creates its runtime artifacts on first launch.

The following directories are intentionally empty when the project is first cloned:

```text
data/
logs/
```

On the first execution of the application:

- A SQLite database (`instrument_results.db`) will be created in the `data` directory.
- An audit log (`audit.log`) will be created in the `logs` directory.
- The required database schema will be initialized automatically.
- No manual database or log file setup is required.

Subsequent executions will reuse the existing database and audit log files, preserving captured records and audit events unless the files are manually removed.

If a clean demonstration environment is desired, simply delete:

```text
data/instrument_results.db
logs/audit.log
```

The application will automatically recreate the files during the next startup.

---

## Future Enhancements

Potential future enhancements include:

- SQL Server integration
- Laboratory Information Management System (LIMS) connectivity
- Support for serial and file-based instrument interfaces
- User authentication and role-based access
- Enhanced audit reporting
- Automatic service startup and monitoring
- Deployment as a packaged Windows application

---

## Author

Patrick Ching

Website: [patrickching.dev](https://www.patrickching.dev)

---

## Version

1.0 Demo