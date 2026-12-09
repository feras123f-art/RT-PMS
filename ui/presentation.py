"""أدوات عرض مشتركة للواجهة العربية."""

import pandas as pd


METRIC_LABELS = {
    "heart_rate": "نبض القلب",
    "spo2": "تشبع الأكسجين",
    "temperature": "درجة الحرارة",
    "respiratory_rate": "معدل التنفس",
}


def translate_alerts(alerts: list[dict]) -> pd.DataFrame:
    """ترجمة حقول التنبيهات للعرض في الواجهة."""
    frame = pd.DataFrame(alerts)
    if frame.empty:
        return frame
    frame = frame.rename(
        columns={
            "timestamp": "وقت التنبيه",
            "patient_id": "رقم المريض",
            "patient_name": "اسم المريض",
            "metric": "المؤشر الحيوي",
            "value": "القراءة",
            "unit": "الوحدة",
            "severity": "مستوى الخطورة",
            "message": "تفاصيل التنبيه",
        }
    )
    frame["مستوى الخطورة"] = frame["مستوى الخطورة"].replace(
        {"WARNING": "تحذير", "CRITICAL": "حرج"}
    )
    frame["المؤشر الحيوي"] = frame["المؤشر الحيوي"].replace(
        {
            "Heart rate": "نبض القلب",
            "SpO₂": "تشبع الأكسجين",
            "Temperature": "درجة الحرارة",
            "Respiratory rate": "معدل التنفس",
        }
    )
    replacements = {
        r"Heart rate is below the configured range": "نبض القلب أقل من المجال المحدد",
        r"Heart rate is above the configured range": "نبض القلب أعلى من المجال المحدد",
        r"SpO₂ is below the configured range": "تشبع الأكسجين أقل من المجال المحدد",
        r"SpO₂ is above the configured range": "تشبع الأكسجين أعلى من المجال المحدد",
        r"Temperature is below the configured range": "درجة الحرارة أقل من المجال المحدد",
        r"Temperature is above the configured range": "درجة الحرارة أعلى من المجال المحدد",
        r"Respiratory rate is below the configured range": "معدل التنفس أقل من المجال المحدد",
        r"Respiratory rate is above the configured range": "معدل التنفس أعلى من المجال المحدد",
    }
    frame["تفاصيل التنبيه"] = frame["تفاصيل التنبيه"].replace(replacements, regex=True)
    return frame


def apply_rtl() -> None:
    """تطبيق تنسيق عربي موحد على صفحات Streamlit."""
    import streamlit as st

    st.markdown(
        """
        <style>
        html, body, [class*="css"] { direction: rtl; text-align: right; }
        [data-testid="stAppViewContainer"],
        [data-testid="stSidebar"],
        [data-testid="stMarkdownContainer"] { direction: rtl; text-align: right; }
        [data-testid="stMetric"] { direction: rtl; text-align: right; }
        [data-testid="stDataFrame"], [data-testid="stTable"] { direction: rtl; }
        </style>
        """,
        unsafe_allow_html=True,
    )
