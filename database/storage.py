"""SQLite persistence for synthetic patient readings and generated alerts."""

from __future__ import annotations

import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator

PROJECT_ROOT = Path(__file__).resolve().parents[1]
_DATA_DIR = Path(os.environ.get("RT_PMS_DATA_DIR", PROJECT_ROOT / "data"))
DEFAULT_DB_PATH = _DATA_DIR / "rt_pms.sqlite3"


def _connect(db_path: str | Path = DEFAULT_DB_PATH) -> sqlite3.Connection:
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    return connection


@contextmanager
def _database(db_path: str | Path = DEFAULT_DB_PATH) -> Iterator[sqlite3.Connection]:
    connection = _connect(db_path)
    try:
        with connection:
            yield connection
    finally:
        connection.close()


def init_database(db_path: str | Path = DEFAULT_DB_PATH) -> None:
    """Create the local database and required tables if they do not exist."""
    with _database(db_path) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS readings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                patient_id TEXT NOT NULL,
                display_name TEXT NOT NULL,
                heart_rate REAL NOT NULL,
                spo2 REAL NOT NULL,
                temperature REAL NOT NULL,
                respiratory_rate REAL NOT NULL
            )
            """
        )
        connection.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_readings_patient_time
            ON readings (patient_id, timestamp)
            """
        )
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                patient_id TEXT NOT NULL,
                patient_name TEXT NOT NULL,
                metric TEXT NOT NULL,
                value REAL NOT NULL,
                unit TEXT NOT NULL,
                severity TEXT NOT NULL,
                message TEXT NOT NULL
            )
            """
        )
        connection.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_alerts_time
            ON alerts (timestamp)
            """
        )

        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS performance_metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                cycle_duration_ms REAL NOT NULL,
                simulation_duration_ms REAL NOT NULL,
                alert_duration_ms REAL NOT NULL,
                storage_duration_ms REAL NOT NULL,
                readings_count INTEGER NOT NULL,
                alerts_count INTEGER NOT NULL
            )
            """
        )
        connection.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_performance_time
            ON performance_metrics (timestamp)
            """
        )


def save_snapshot(
    readings: list[dict[str, Any]],
    alerts: list[dict[str, Any]],
    db_path: str | Path = DEFAULT_DB_PATH,
) -> None:
    """Persist one simulation snapshot and its alerts in a single transaction."""
    with _database(db_path) as connection:
        connection.executemany(
            """
            INSERT INTO readings (
                timestamp, patient_id, display_name, heart_rate,
                spo2, temperature, respiratory_rate
            ) VALUES (
                :timestamp, :patient_id, :display_name, :heart_rate,
                :spo2, :temperature, :respiratory_rate
            )
            """,
            readings,
        )
        if alerts:
            connection.executemany(
                """
                INSERT INTO alerts (
                    timestamp, patient_id, patient_name, metric,
                    value, unit, severity, message
                ) VALUES (
                    :timestamp, :patient_id, :patient_name, :metric,
                    :value, :unit, :severity, :message
                )
                """,
                alerts,
            )


def get_recent_readings(
    limit: int = 100,
    patient_id: str | None = None,
    db_path: str | Path = DEFAULT_DB_PATH,
) -> list[dict[str, Any]]:
    """Return recent readings, optionally filtered to one patient."""
    if limit < 1:
        raise ValueError("limit must be greater than zero")

    with _database(db_path) as connection:
        if patient_id:
            rows = connection.execute(
                """
                SELECT * FROM readings
                WHERE patient_id = ?
                ORDER BY id DESC LIMIT ?
                """,
                (patient_id, limit),
            ).fetchall()
        else:
            rows = connection.execute(
                "SELECT * FROM readings ORDER BY id DESC LIMIT ?", (limit,)
            ).fetchall()
    return [dict(row) for row in reversed(rows)]


def get_recent_alerts(
    limit: int = 100,
    db_path: str | Path = DEFAULT_DB_PATH,
) -> list[dict[str, Any]]:
    """Return the most recently recorded alerts in chronological order."""
    if limit < 1:
        raise ValueError("limit must be greater than zero")

    with _database(db_path) as connection:
        rows = connection.execute(
            "SELECT * FROM alerts ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
    return [dict(row) for row in reversed(rows)]


def get_patient_ids(db_path: str | Path = DEFAULT_DB_PATH) -> list[str]:
    """Return distinct patient IDs present in the readings table."""
    with _database(db_path) as connection:
        rows = connection.execute(
            "SELECT DISTINCT patient_id FROM readings ORDER BY patient_id"
        ).fetchall()
    return [str(row["patient_id"]) for row in rows]


def save_performance_metric(
    metric: dict[str, Any],
    db_path: str | Path = DEFAULT_DB_PATH,
) -> None:
    """احفظ قياسات أداء دورة محاكاة واحدة."""
    with _database(db_path) as connection:
        connection.execute(
            """
            INSERT INTO performance_metrics (
                timestamp, cycle_duration_ms, simulation_duration_ms,
                alert_duration_ms, storage_duration_ms, readings_count, alerts_count
            ) VALUES (
                :timestamp, :cycle_duration_ms, :simulation_duration_ms,
                :alert_duration_ms, :storage_duration_ms, :readings_count, :alerts_count
            )
            """,
            metric,
        )


def get_recent_performance_metrics(
    limit: int = 100,
    db_path: str | Path = DEFAULT_DB_PATH,
) -> list[dict[str, Any]]:
    """استرجع أحدث قياسات الأداء بترتيب زمني."""
    if limit < 1:
        raise ValueError("limit must be greater than zero")
    with _database(db_path) as connection:
        rows = connection.execute(
            "SELECT * FROM performance_metrics ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
    return [dict(row) for row in reversed(rows)]
