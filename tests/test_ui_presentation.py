import plotly.graph_objects as go

from ui.presentation import METRIC_LABELS, style_figure, translate_alerts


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



def test_style_figure_preserves_distinct_colors_for_comparison_lines() -> None:
    figure = go.Figure()
    figure.add_scatter(x=[1, 2], y=[2, 3], mode="lines", line={"color": "#ff0000"})
    figure.add_scatter(x=[1, 2], y=[3, 2], mode="lines", line={"color": "#00ff00"})

    style_figure(figure)

    assert figure.data[0].line.color == "#ff0000"
    assert figure.data[1].line.color == "#00ff00"
    assert figure.data[0].line.width == 2.8


def test_style_figure_uses_brand_color_for_single_line() -> None:
    figure = go.Figure()
    figure.add_scatter(x=[1, 2], y=[2, 3], mode="lines")

    style_figure(figure)

    assert figure.data[0].line.color == "#36c5d8"
