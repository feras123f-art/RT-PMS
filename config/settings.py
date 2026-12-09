"""Central configuration for the RT-PMS educational simulation."""

from dataclasses import dataclass


@dataclass(frozen=True)
class SimulationSettings:
    patient_count: int = 10
    update_interval_seconds: int = 2
    history_limit: int = 300
    random_seed: int | None = 42


SETTINGS = SimulationSettings()

# Educational thresholds only; these are not clinical decision rules.
VITAL_RANGES = {
    "heart_rate": (60.0, 100.0),
    "spo2": (95.0, 100.0),
    "temperature": (36.1, 37.5),
    "respiratory_rate": (12.0, 20.0),
}
