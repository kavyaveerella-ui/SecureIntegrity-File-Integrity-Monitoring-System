# SecureIntegrity — File Integrity Monitoring System

A professional Flask-based **File Integrity Monitoring (FIM)** system that detects unauthorized
changes to files and directories using cryptographic hashing (SHA-256, MD5, SHA-1).

---

## Quick Start

### 1. Create a virtual environment & install dependencies

```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

pip install -r requirements.txt
```

### 2. Configure environment

The `.env` file is pre-configured for development. Update `SECRET_KEY` in production.

### 3. Initialize the database

```bash
flask init-db
# OR use Flask-Migrate:
flask db init
flask db migrate -m "Initial migration"
flask db upgrade
```

### 4. Run the application

```bash
python run.py
```

App runs at **http://127.0.0.1:5001/**

---

## Features

| Feature | Description |
|---|---|
| 🔐 Authentication | Register/Login/Logout with bcrypt-hashed passwords |
| 📁 Watch Paths | Add directories or files to monitor |
| 📐 Baseline Hashing | SHA-256/MD5/SHA-1 cryptographic baseline snapshots |
| 🔍 Scan Engine | Detect MODIFIED / DELETED / ADDED files vs baseline |
| 📊 Dashboard | Stats, 14-day activity chart, recent alerts |
| 📋 Reports | Paginated scan history with per-file diff viewer |
| 🔔 Alerts | In-app notifications with severity levels |
| ⏱ Auto-scan | APScheduler runs scheduled scans in background |

---

## Project Structure

```
app/
├── auth/           # Login, Register, Logout
├── dashboard/      # Stats + charts
├── monitor/        # Watch path management + manual scans
├── integrity/      # Baseline establishment + viewing
├── reports/        # Scan history + detail diff view
├── models/         # SQLAlchemy ORM models
├── utils/          # hashing.py, monitor.py, alerts.py
├── services/       # APScheduler background service
├── templates/      # Jinja2 HTML templates
└── static/         # CSS (dark glassmorphism) + JS (Chart.js)
```

---

## Email Alerts

Email alerts are stubbed in `app/utils/alerts.py`. To enable, configure `MAIL_*`
variables in `.env` and wire Flask-Mail in the alerts dispatcher.

---

## Tech Stack

- **Flask** 3.0 + Flask-Login + Flask-WTF + Flask-SQLAlchemy + Flask-Migrate
- **SQLite** (default) — swap `DEV_DATABASE_URL` in `.env` for PostgreSQL/MySQL
- **APScheduler** 3.x — background auto-scan
- **Chart.js** 4.x — dashboard visualizations
- **Inter + JetBrains Mono** — Google Fonts
"# SecureIntegrity-File-Integrity-Monitoring-System" 
