from ui.presentation import METRIC_LABELS, translate_alerts


def test_metric_labels_cover_all_four_vitals() -> None:
    assert set(METRIC_LABELS) == {
        "heart_rate",
        "spo2",
        "temperature",
        "respiratory_rate",
    }


def test_translate_alerts_returns_arabic_columns_and_severity() -> None:
    alerts = [
        {
            "id": 1,
            "timestamp": "2026-12-09T10:00:00+00:00",
            "patient_id": "P-001",
            "patient_name": "Patient 01",
            "metric": "Heart rate",
            "value": 125.0,
            "unit": "bpm",
            "severity": "CRITICAL",
            "message": "Heart rate is above the configured range (125 bpm).",
        }
    ]

    frame = translate_alerts(alerts)

    assert frame.loc[0, "المؤشر الحيوي"] == "نبض القلب"
    assert frame.loc[0, "مستوى الخطورة"] == "حرج"
    assert frame.loc[0, "تفاصيل التنبيه"].startswith("نبض القلب أعلى")


def test_translate_alerts_handles_empty_input() -> None:
    assert translate_alerts([]).empty
