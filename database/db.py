import sqlite3
from datetime import datetime
from pathlib import Path


def get_connection(database_path: Path) -> sqlite3.Connection:
    database_path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(database_path)
    connection.row_factory = sqlite3.Row
    return connection


def init_db(database_path: Path) -> None:
    schema_path = Path(__file__).with_name("schema.sql")
    with get_connection(database_path) as connection:
        connection.executescript(schema_path.read_text(encoding="utf-8"))


def insert_detection(
    database_path: Path,
    detection_type: str,
    input_text: str,
    result: str,
    confidence: float,
    web_risk_status: str = "not_checked",
    threats: str = "",
) -> int:
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with get_connection(database_path) as connection:
        cursor = connection.execute(
            """
            INSERT INTO detections (
                detection_type,
                input_text,
                result,
                confidence,
                web_risk_status,
                threats,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                detection_type,
                input_text,
                result,
                confidence,
                web_risk_status,
                threats,
                created_at,
            ),
        )
        return int(cursor.lastrowid)


def get_history(database_path: Path, limit: int = 100) -> list[dict]:
    with get_connection(database_path) as connection:
        rows = connection.execute(
            """
            SELECT *
            FROM detections
            ORDER BY created_at DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
    return [dict(row) for row in rows]