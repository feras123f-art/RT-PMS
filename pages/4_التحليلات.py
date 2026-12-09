"""صفحة التحليلات الإحصائية."""

import pandas as pd
import plotly.express as px
import streamlit as st

from analytics.anomalies import describe_trend, detect_anomalies
from config.settings import SETTINGS
from database.storage import get_patient_ids, get_recent_readings, init_database
from ui.presentation import METRIC_LABELS, apply_rtl, page_header, style_figure

st.set_page_config(page_title="التحليلات والاتجاهات | RT-PMS", page_icon="📈", layout="wide")
apply_rtl()
init_database()
page_header("التحليلات والاتجاهات", "قراءة إحصائية للبيانات الاصطناعية واكتشاف القيم غير المعتادة.", "DATA ANALYTICS")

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
style_figure(chart)
st.plotly_chart(chart, use_container_width=True)

anomalies = detect_anomalies(values)
st.markdown('<div class="rt-section">القراءات غير المعتادة إحصائياً</div>', unsafe_allow_html=True)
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

st.markdown('<div class="rt-section">مقارنة المؤشرات الحيوية</div>', unsafe_allow_html=True)
show_comparison = st.checkbox(
    "عرض مقارنة الاتجاهات للمؤشرات الأربعة",
    value=False,
    help="تُحوّل القيم إلى درجات معيارية لتسهيل مقارنة شكل التغير رغم اختلاف وحدات القياس.",
)
if show_comparison:
    comparison = frame[["timestamp", *METRIC_LABELS.keys()]].copy()
    comparison_labels = {}
    for key, label in METRIC_LABELS.items():
        series = comparison[key].astype(float)
        deviation = float(series.std(ddof=0))
        if deviation == 0:
            comparison[key] = 0.0
        else:
            comparison[key] = (series - float(series.mean())) / deviation
        comparison_labels[key] = label
    comparison = comparison.rename(columns=comparison_labels)
    comparison_long = comparison.melt(
        id_vars="timestamp",
        var_name="المؤشر الحيوي",
        value_name="الدرجة المعيارية",
    )
    comparison_chart = px.line(
        comparison_long,
        x="timestamp",
        y="الدرجة المعيارية",
        color="المؤشر الحيوي",
        title="مقارنة الاتجاهات النسبية للمؤشرات الأربعة",
        labels={
            "timestamp": "الوقت (UTC)",
            "الدرجة المعيارية": "عدد الانحرافات المعيارية عن المتوسط",
            "المؤشر الحيوي": "المؤشر",
        },
    )
    style_figure(comparison_chart)
    st.plotly_chart(comparison_chart, use_container_width=True)
    st.caption(
        "المقارنة معيارية إحصائياً وليست مقارنة بين القيم الطبية أو مستويات الخطورة. "
        "القيمة الموجبة أعلى من متوسط السلسلة والسالبة أدنى منه."
    )

