from analytics.anomalies import describe_trend, detect_anomalies


def test_detect_anomaly_in_stable_series() -> None:
    values = [70.0, 71.0, 70.0, 69.0, 70.0, 71.0, 70.0, 69.0, 70.0, 120.0]
    anomalies = detect_anomalies(values)
    assert len(anomalies) == 1
    assert anomalies[0]["index"] == 9
    assert anomalies[0]["value"] == 120.0


def test_insufficient_values_do_not_create_anomalies() -> None:
    assert detect_anomalies([1.0, 2.0, 3.0]) == []


def test_describe_increasing_trend() -> None:
    result = describe_trend([1.0, 2.0, 3.0, 4.0, 5.0, 6.0])
    assert result["direction"] == "increasing"
    assert result["change"] > 0


def test_describe_stable_trend() -> None:
    result = describe_trend([5.0, 5.0, 5.0, 5.0])
    assert result["direction"] == "stable"
    assert result["change"] == 0.0
