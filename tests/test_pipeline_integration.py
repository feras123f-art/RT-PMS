from alerts.rules import evaluate_readings
from database.storage import (
    get_recent_alerts,
    get_recent_readings,
    init_database,
    save_snapshot,
)
from simulation.engine import SimulationEngine


def test_simulation_alert_and_storage_pipeline(tmp_path) -> None:
    db_path = tmp_path / "pipeline.sqlite3"
    init_database(db_path)

    readings = SimulationEngine(seed=21).step()
    readings[0]["spo2"] = 82.0
    alerts = evaluate_readings(readings)

    save_snapshot(
        readings,
        [alert.to_dict() for alert in alerts],
        db_path=db_path,
    )

    stored_readings = get_recent_readings(limit=20, db_path=db_path)
    stored_alerts = get_recent_alerts(limit=20, db_path=db_path)

    assert len(stored_readings) == 10
    assert stored_readings[0]["patient_id"] == "P-001"
    assert any(
        alert["patient_id"] == "P-001"
        and alert["metric"] == "SpO₂"
        and alert["severity"] == "CRITICAL"
        for alert in stored_alerts
    )
