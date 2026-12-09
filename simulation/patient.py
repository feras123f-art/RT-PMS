"""Data model for a synthetic patient in the RT-PMS simulation."""

from dataclasses import dataclass


@dataclass
class Patient:
    patient_id: str
    display_name: str
    heart_rate: float = 75.0
    spo2: float = 98.0
    temperature: float = 36.8
    respiratory_rate: float = 16.0

    def to_dict(self) -> dict[str, str | float]:
        """Return a dashboard-friendly representation of this patient."""
        return {
            "patient_id": self.patient_id,
            "display_name": self.display_name,
            "heart_rate": self.heart_rate,
            "spo2": self.spo2,
            "temperature": self.temperature,
            "respiratory_rate": self.respiratory_rate,
        }
