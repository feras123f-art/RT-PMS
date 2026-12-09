from simulation.engine import SimulationEngine


def test_engine_creates_ten_synthetic_patients() -> None:
    engine = SimulationEngine(seed=7)
    assert len(engine.patients) == 10
    assert engine.patients[0].patient_id == "P-001"
    assert engine.patients[-1].patient_id == "P-010"


def test_step_returns_all_vital_signs_and_timestamp() -> None:
    engine = SimulationEngine(seed=7)
    readings = engine.step()

    assert len(readings) == 10
    required_fields = {
        "patient_id",
        "display_name",
        "heart_rate",
        "spo2",
        "temperature",
        "respiratory_rate",
        "timestamp",
    }
    assert required_fields.issubset(readings[0])
    assert all(reading["timestamp"] for reading in readings)


def test_generated_values_stay_within_simulation_bounds() -> None:
    engine = SimulationEngine(seed=7)
    for _ in range(50):
        readings = engine.step()

    for reading in readings:
        assert 45.0 <= reading["heart_rate"] <= 140.0
        assert 88.0 <= reading["spo2"] <= 100.0
        assert 35.0 <= reading["temperature"] <= 40.5
        assert 7.0 <= reading["respiratory_rate"] <= 35.0
