from alerts.rules import evaluate_readings


def _reading(**overrides: object) -> dict[str, object]:
    reading: dict[str, object] = {
        "patient_id": "P-001",
        "display_name": "Patient 01",
        "timestamp": "2026-01-01T00:00:00+00:00",
        "heart_rate": 75.0,
        "spo2": 98.0,
        "temperature": 36.8,
        "respiratory_rate": 16.0,
    }
    reading.update(overrides)
    return reading


def test_normal_reading_creates_no_alerts() -> None:
    assert evaluate_readings([_reading()]) == []


def test_warning_is_created_outside_warning_range() -> None:
    alerts = evaluate_readings([_reading(heart_rate=105.0)])
    assert len(alerts) == 1
    assert alerts[0].severity == "WARNING"
    assert alerts[0].metric == "Heart rate"


def test_critical_alert_is_created_outside_critical_limit() -> None:
    alerts = evaluate_readings([_reading(spo2=87.0)])
    assert len(alerts) == 1
    assert alerts[0].severity == "CRITICAL"
    assert alerts[0].patient_id == "P-001"


def test_multiple_metrics_can_create_multiple_alerts() -> None:
    alerts = evaluate_readings([_reading(heart_rate=45.0, respiratory_rate=32.0)])
    assert len(alerts) == 2
    assert all(alert.severity == "CRITICAL" for alert in alerts)
