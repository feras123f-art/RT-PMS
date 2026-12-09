"""صفحة التحليلات الإحصائية."""

import pandas as pd
import plotly.express as px
import streamlit as st

from analytics.anomalies import describe_trend, detect_anomalies
from config.settings import SETTINGS
from database.storage import get_patient_ids, get_recent_readings, init_database
from ui.presentation import METRIC_LABELS, apply_rtl

apply_rtl()
init_database()
st.title("📈 التحليلات والاتجاهات")
st.caption("تحليل إحصائي تعليمي للقراءات الاصطناعية، وليس تشخيصاً طبياً.")

patient_ids = get_patient_ids()
if not patient_ids:
    st.info("لا توجد بيانات بعد. ابدأ المحاكاة من الصفحة الرئيسية.")
    st.stop()

left, right = st.columns(2)
patient_id = left.selectbox("المريض", patient_ids)
metric = right.selectbox(
    "المؤشر الحيوي", list(METRIC_LABELS),
    format_func=lambda key: METRIC_LABELS[key],
)
records = get_recent_readings(limit=SETTINGS.history_limit, patient_id=patient_id)
frame = pd.DataFrame(records)
if frame.empty:
    st.info("لا توجد قراءات كافية.")
    st.stop()

values = frame[metric].astype(float).tolist()
trend = describe_trend(values)
labels = {
    "increasing": "تصاعدي",
    "decreasing": "تنازلي",
    "stable": "مستقر",
    "insufficient_data": "بيانات غير كافية",
}
a, b, c = st.columns(3)
a.metric("الاتجاه", labels[str(trend["direction"])])
b.metric("عدد القراءات", len(values))
c.metric("التغير بين متوسطَي النصفين", trend.get("change", 0.0))

frame["timestamp"] = pd.to_datetime(frame["timestamp"], utc=True)
chart = px.line(
    frame, x="timestamp", y=metric, markers=True,
    title=f"{METRIC_LABELS[metric]} — {patient_id}",
    labels={"timestamp": "الوقت (UTC)", metric: METRIC_LABELS[metric]},
)
st.plotly_chart(chart, use_container_width=True)

anomalies = detect_anomalies(values)
st.subheader("القراءات غير المعتادة إحصائياً")
if anomalies:
    rows = [
        {
            "وقت القراءة": str(frame.iloc[int(item["index"])]["timestamp"]),
            "القيمة": item["value"],
            "درجة الابتعاد": round(float(item["score"]), 2),
        }
        for item in anomalies
    ]
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
else:
    st.info("لم يتم اكتشاف قيم غير معتادة وفق عتبة التحليل الحالية، أو أن عدد القراءات غير كافٍ.")
st.caption("يعتمد الكشف على الوسيط والانحراف المطلق الوسيط، مع مسار بديل عند MAD يساوي صفراً.")
