-- SecureIntegrity Database Schema
-- Generated for reference; actual tables are managed by Flask-Migrate / SQLAlchemy

CREATE TABLE IF NOT EXISTS users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    username      TEXT UNIQUE NOT NULL,
    email         TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    created_at    DATETIME DEFAULT CURRENT_TIMESTAMP,
    is_active     BOOLEAN DEFAULT 1
);

CREATE TABLE IF NOT EXISTS watch_paths (
    id                    INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id               INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    path                  TEXT NOT NULL,
    label                 TEXT,
    algorithm             TEXT DEFAULT 'sha256',
    is_active             BOOLEAN DEFAULT 1,
    scan_interval_minutes INTEGER DEFAULT 60,
    has_baseline          BOOLEAN DEFAULT 0,
    created_at            DATETIME DEFAULT CURRENT_TIMESTAMP,
    last_scanned_at       DATETIME
);

CREATE TABLE IF NOT EXISTS file_records (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    watch_path_id  INTEGER NOT NULL REFERENCES watch_paths(id) ON DELETE CASCADE,
    file_path      TEXT NOT NULL,
    file_hash      TEXT NOT NULL,
    file_size      INTEGER,
    last_modified  REAL,
    baseline_at    DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS scan_results (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    watch_path_id  INTEGER NOT NULL REFERENCES watch_paths(id) ON DELETE CASCADE,
    scanned_at     DATETIME DEFAULT CURRENT_TIMESTAMP,
    total_files    INTEGER DEFAULT 0,
    modified_count INTEGER DEFAULT 0,
    deleted_count  INTEGER DEFAULT 0,
    added_count    INTEGER DEFAULT 0,
    status         TEXT DEFAULT 'clean',
    error_message  TEXT
);

CREATE TABLE IF NOT EXISTS scan_events (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    scan_result_id INTEGER NOT NULL REFERENCES scan_results(id) ON DELETE CASCADE,
    file_path      TEXT NOT NULL,
    event_type     TEXT NOT NULL,
    old_hash       TEXT,
    new_hash       TEXT,
    old_size       INTEGER,
    new_size       INTEGER
);

CREATE TABLE IF NOT EXISTS alerts (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id        INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    scan_result_id INTEGER REFERENCES scan_results(id),
    message        TEXT NOT NULL,
    severity       TEXT DEFAULT 'info',
    is_read        BOOLEAN DEFAULT 0,
    created_at     DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Indexes
CREATE INDEX IF NOT EXISTS ix_watch_paths_user_id    ON watch_paths(user_id);
CREATE INDEX IF NOT EXISTS ix_file_records_wp_id     ON file_records(watch_path_id);
CREATE INDEX IF NOT EXISTS ix_scan_results_wp_id     ON scan_results(watch_path_id);
CREATE INDEX IF NOT EXISTS ix_scan_results_scanned   ON scan_results(scanned_at);
CREATE INDEX IF NOT EXISTS ix_scan_events_sr_id      ON scan_events(scan_result_id);
CREATE INDEX IF NOT EXISTS ix_alerts_user_id         ON alerts(user_id);
CREATE INDEX IF NOT EXISTS ix_alerts_is_read         ON alerts(is_read);
