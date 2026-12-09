"""Generate synthetic vital-sign readings for educational use only."""

from __future__ import annotations

import random
from datetime import datetime, timezone

from config.settings import SETTINGS
from simulation.patient import Patient


class SimulationEngine:
    """Maintain and update a fixed population of synthetic patients."""

    def __init__(self, seed: int | None = SETTINGS.random_seed) -> None:
        self._random = random.Random(seed)
        self.patients = [
            Patient(patient_id=f"P-{index:03d}", display_name=f"Patient {index:02d}")
            for index in range(1, SETTINGS.patient_count + 1)
        ]

    def step(self) -> list[dict[str, str | float]]:
        """Advance the simulation once and return a timestamped snapshot."""
        timestamp = datetime.now(timezone.utc).isoformat()
        snapshot: list[dict[str, str | float]] = []

        for patient in self.patients:
            patient.heart_rate = self._bounded_walk(patient.heart_rate, 2.5, 45.0, 140.0)
            patient.spo2 = self._bounded_walk(patient.spo2, 0.4, 88.0, 100.0)
            patient.temperature = self._bounded_walk(patient.temperature, 0.08, 35.0, 40.5)
            patient.respiratory_rate = self._bounded_walk(
                patient.respiratory_rate, 0.7, 7.0, 35.0
            )
            row = patient.to_dict()
            row["timestamp"] = timestamp
            snapshot.append(row)

        return snapshot

    def _bounded_walk(
        self, current: float, volatility: float, lower: float, upper: float
    ) -> float:
        value = current + self._random.gauss(0.0, volatility)
        return round(min(upper, max(lower, value)), 1)
