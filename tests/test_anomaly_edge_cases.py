from analytics.anomalies import describe_trend, detect_anomalies


def test_constant_series_has_no_anomalies() -> None:
    assert detect_anomalies([5.0] * 12) == []


def test_zero_mad_fallback_detects_a_distant_value() -> None:
    values = [10.0] * 11 + [100.0]
    anomalies = detect_anomalies(values)

    assert len(anomalies) == 1
    assert anomalies[0]["index"] == 11
    assert anomalies[0]["value"] == 100.0


def test_trend_with_odd_number_of_values_is_supported() -> None:
    result = describe_trend([1.0, 2.0, 3.0, 4.0, 5.0])

    assert result["direction"] == "increasing"
    assert result["first_mean"] == 1.5
    assert result["last_mean"] == 4.0
