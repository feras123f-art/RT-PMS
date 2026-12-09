from database.storage import (
    get_recent_performance_metrics,
    init_database,
    save_performance_metric,
)


def _metric(second: int, duration: float) -> dict[str, object]:
    return {
        "timestamp": f"2026-12-09T10:00:{second:02d}+00:00",
        "cycle_duration_ms": duration,
        "simulation_duration_ms": 1.0,
        "alert_duration_ms": 2.0,
        "storage_duration_ms": 3.0,
        "readings_count": 10,
        "alerts_count": 0,
    }


def test_performance_metrics_keep_chronological_order(tmp_path) -> None:
    db_path = tmp_path / "performance.sqlite3"
    init_database(db_path)

    save_performance_metric(_metric(1, 10.0), db_path)
    save_performance_metric(_metric(2, 20.0), db_path)
    save_performance_metric(_metric(3, 30.0), db_path)

    rows = get_recent_performance_metrics(limit=2, db_path=db_path)
    assert [row["cycle_duration_ms"] for row in rows] == [20.0, 30.0]


def test_performance_metrics_reject_non_positive_limit(tmp_path) -> None:
    db_path = tmp_path / "performance.sqlite3"
    init_database(db_path)

    for invalid_limit in (0, -1):
        try:
            get_recent_performance_metrics(limit=invalid_limit, db_path=db_path)
        except ValueError as error:
            assert "greater than zero" in str(error)
        else:
            raise AssertionError("Expected ValueError for a non-positive limit")
