"""اكتشاف إحصائي تعليمي للقيم غير المعتادة في السلاسل الزمنية."""

from __future__ import annotations

from statistics import median
from typing import Sequence


def detect_anomalies(
    values: Sequence[float],
    minimum_samples: int = 10,
    threshold: float = 3.5,
) -> list[dict[str, float | int]]:
    """حدد القيم البعيدة عن وسيط السلسلة باستخدام الانحراف المطلق الوسيط."""
    numeric_values = [float(value) for value in values]
    if len(numeric_values) < minimum_samples:
        return []

    center = median(numeric_values)
    deviations = [abs(value - center) for value in numeric_values]
    mad = median(deviations)

    if mad == 0:
        # عندما تكون MAD صفراً، يستخدم Z-score كبديل.
        # وجود قيمة شاذة منفردة قد يرفع الانحراف المعياري ويخفض Z-score؛
        # لذلك نستخدم حداً أدنى عملياً قدره 3.0 لهذا المسار فقط.
        mean = sum(numeric_values) / len(numeric_values)
        variance = sum((value - mean) ** 2 for value in numeric_values) / len(numeric_values)
        standard_deviation = variance ** 0.5
        if standard_deviation == 0:
            return []
        fallback_threshold = min(threshold, 3.0)
        return [
            {
                "index": index,
                "value": value,
                "score": abs(value - mean) / standard_deviation,
            }
            for index, value in enumerate(numeric_values)
            if abs(value - mean) / standard_deviation >= fallback_threshold
        ]

    robust_scale = 1.4826 * mad
    results: list[dict[str, float | int]] = []
    for index, value in enumerate(numeric_values):
        score = abs(value - center) / robust_scale
        if score >= threshold:
            results.append({"index": index, "value": value, "score": score})
    return results


def describe_trend(values: Sequence[float]) -> dict[str, float | str]:
    """لخص اتجاه السلسلة بمقارنة متوسط نصفها الأخير بالأول."""
    numeric_values = [float(value) for value in values]
    if len(numeric_values) < 4:
        return {"direction": "insufficient_data", "change": 0.0}

    midpoint = len(numeric_values) // 2
    first_mean = sum(numeric_values[:midpoint]) / midpoint
    last_values = numeric_values[midpoint:]
    last_mean = sum(last_values) / len(last_values)
    change = last_mean - first_mean

    if abs(change) < 1e-9:
        direction = "stable"
    elif change > 0:
        direction = "increasing"
    else:
        direction = "decreasing"

    return {
        "direction": direction,
        "change": round(change, 3),
        "first_mean": round(first_mean, 3),
        "last_mean": round(last_mean, 3),
    }
