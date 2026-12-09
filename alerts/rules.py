"""Evaluate synthetic vital signs against educational alert thresholds.

These thresholds are demonstration settings only. They are not clinical
recommendations and must not be used for real patient-care decisions.
"""

from dataclasses import dataclass
from typing import Literal


Severity = Literal["WARNING", "CRITICAL"]


@dataclass(frozen=True)
class Alert:
    patient_id: str
    patient_name: str
    metric: str
    value: float
    unit: str
    severity: Severity
    message: str
    timestamp: str

    def to_dict(self) -> dict[str, str | float]:
        return {
            "timestamp": self.timestamp,
            "patient_id": self.patient_id,
            "patient_name": self.patient_name,
            "metric": self.metric,
            "value": self.value,
            "unit": self.unit,
            "severity": self.severity,
            "message": self.message,
        }


# (metric, display label, unit, warning low, warning high,
#  critical low, critical high)
RULES: tuple[tuple[str, str, str, float, float, float, float], ...] = (
    ("heart_rate", "Heart rate", "bpm", 60.0, 100.0, 50.0, 120.0),
    ("spo2", "SpO₂", "%", 95.0, 100.0, 90.0, 100.0),
    ("temperature", "Temperature", "°C", 36.1, 37.5, 35.5, 38.5),
    ("respiratory_rate", "Respiratory rate", "/min", 12.0, 20.0, 8.0, 30.0),
)


def evaluate_readings(readings: list[dict[str, object]]) -> list[Alert]:
    """Return alerts for values outside the configured demonstration ranges."""
    alerts: list[Alert] = []

    for reading in readings:
        timestamp = str(reading.get("timestamp", ""))
        patient_id = str(reading.get("patient_id", "UNKNOWN"))
        patient_name = str(reading.get("display_name", patient_id))

        for key, label, unit, warning_low, warning_high, critical_low, critical_high in RULES:
            raw_value = reading.get(key)
            if not isinstance(raw_value, (int, float)):
                continue
            value = float(raw_value)

            if value < critical_low or value > critical_high:
                severity: Severity = "CRITICAL"
            elif value < warning_low or value > warning_high:
                severity = "WARNING"
            else:
                continue

            direction = "below" if value < warning_low else "above"
            alerts.append(
                Alert(
                    patient_id=patient_id,
                    patient_name=patient_name,
                    metric=label,
                    value=value,
                    unit=unit,
                    severity=severity,
                    message=f"{label} is {direction} the configured range ({value:g} {unit}).",
                    timestamp=timestamp,
                )
            )

    return alerts
