from database.storage import (
    get_recent_alerts,
    get_recent_readings,
    get_patient_ids,
    get_recent_performance_metrics,
    save_performance_metric,
    init_database,
    save_snapshot,
)


def _reading(patient_id: str = "P-001") -> dict[str, object]:
    return {
        "timestamp": "2026-12-09T10:00:00+00:00",
        "patient_id": patient_id,
        "display_name": "Patient 01",
        "heart_rate": 75.0,
        "spo2": 98.0,
        "temperature": 36.8,
        "respiratory_rate": 16.0,
    }


def _alert() -> dict[str, object]:
    return {
        "timestamp": "2026-12-09T10:00:00+00:00",
        "patient_id": "P-001",
        "patient_name": "Patient 01",
        "metric": "Heart rate",
        "value": 105.0,
        "unit": "bpm",
        "severity": "WARNING",
        "message": "Heart rate is above the configured range.",
    }


def test_database_initializes_and_persists_readings(tmp_path) -> None:
    db_path = tmp_path / "test.sqlite3"
    init_database(db_path)
    save_snapshot([_reading()], [], db_path)

    rows = get_recent_readings(db_path=db_path)
    assert len(rows) == 1
    assert rows[0]["patient_id"] == "P-001"
    assert rows[0]["heart_rate"] == 75.0


def test_database_persists_alerts(tmp_path) -> None:
    db_path = tmp_path / "test.sqlite3"
    init_database(db_path)
    save_snapshot([_reading()], [_alert()], db_path)

    alerts = get_recent_alerts(db_path=db_path)
    assert len(alerts) == 1
    assert alerts[0]["severity"] == "WARNING"
    assert alerts[0]["metric"] == "Heart rate"


def test_readings_can_be_filtered_by_patient(tmp_path) -> None:
    db_path = tmp_path / "test.sqlite3"
    init_database(db_path)
    save_snapshot([_reading("P-001"), _reading("P-002")], [], db_path)

    rows = get_recent_readings(patient_id="P-002", db_path=db_path)
    assert len(rows) == 1
    assert rows[0]["patient_id"] == "P-002"


def test_patient_ids_returns_distinct_sorted_values(tmp_path) -> None:
    db_path = tmp_path / "test.sqlite3"
    init_database(db_path)
    save_snapshot([_reading("P-002"), _reading("P-001")], [], db_path)

    assert get_patient_ids(db_path) == ["P-001", "P-002"]


def test_performance_metrics_are_saved_and_retrieved(tmp_path) -> None:
    db_path = tmp_path / "test.sqlite3"
    init_database(db_path)
    metric = {
        "timestamp": "2026-12-09T10:00:00+00:00",
        "cycle_duration_ms": 12.5,
        "simulation_duration_ms": 2.0,
        "alert_duration_ms": 1.5,
        "storage_duration_ms": 8.0,
        "readings_count": 10,
        "alerts_count": 1,
    }
    save_performance_metric(metric, db_path)

    rows = get_recent_performance_metrics(db_path=db_path)
    assert len(rows) == 1
    assert rows[0]["cycle_duration_ms"] == 12.5
    assert rows[0]["readings_count"] == 10
