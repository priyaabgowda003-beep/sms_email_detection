CREATE TABLE IF NOT EXISTS detections (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    detection_type TEXT NOT NULL,
    input_text TEXT NOT NULL,
    result TEXT NOT NULL,
    confidence REAL NOT NULL,
    web_risk_status TEXT NOT NULL DEFAULT 'not_checked',
    threats TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);