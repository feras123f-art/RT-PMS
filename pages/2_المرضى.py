"""صفحة تفاصيل المرضى والقراءات التاريخية."""

import pandas as pd
import plotly.express as px
import streamlit as st

from config.settings import SETTINGS
from database.storage import get_patient_ids, get_recent_readings, init_database
from ui.presentation import METRIC_LABELS, apply_rtl, page_header, style_figure

st.set_page_config(page_title="ملفات المرضى الافتراضيين | RT-PMS", page_icon="👥", layout="wide")
apply_rtl()
init_database()
page_header("ملفات المرضى الافتراضيين", "استعراض القراءات المحفوظة والمؤشرات الحيوية لكل مريض.", "PATIENT PROFILES")

patient_ids = get_patient_ids()
if not patient_ids:
    st.info("لا توجد قراءات محفوظة بعد. افتح الصفحة الرئيسية لبدء المحاكاة.")
    st.stop()

patient_id = st.selectbox("اختر رقم المريض", patient_ids)
history = get_recent_readings(limit=SETTINGS.history_limit, patient_id=patient_id)
frame = pd.DataFrame(history)
if frame.empty:
    st.info("لا توجد بيانات تاريخية لهذا المريض.")
    st.stop()

latest = frame.iloc[-1]
st.markdown(
    f'<div class="rt-patient-card"><div class="rt-patient-top">'
    f'<div><div class="rt-patient-name">ملف المريض {patient_id}</div>'
    f'<div class="rt-patient-id">سجل تاريخي للقراءات الاصطناعية المحفوظة</div></div>'
    f'<span class="rt-status rt-status-ok">ملف افتراضي</span></div>'
    f'<div class="rt-hero-sub">عدد القراءات المتاحة: {len(frame)}'
    f' &nbsp; | &nbsp; آخر قراءة محفوظة: {latest["timestamp"]}</div></div>',
    unsafe_allow_html=True,
)
columns = st.columns(4)
for column, (key, label) in zip(columns, METRIC_LABELS.items()):
    column.metric(label, f"{latest[key]:.1f}")

st.markdown('<div class="rt-section">سجل القراءات الحيوية</div>', unsafe_allow_html=True)
display = frame.rename(
    columns={
        "timestamp": "وقت القراءة",
        "patient_id": "رقم المريض",
        "display_name": "اسم المريض",
        "heart_rate": "نبض القلب",
        "spo2": "تشبع الأكسجين",
        "temperature": "درجة الحرارة",
        "respiratory_rate": "معدل التنفس",
    }
).drop(columns=["id"], errors="ignore")
st.dataframe(display, use_container_width=True, hide_index=True)

st.markdown('<div class="rt-section">استكشاف المؤشرات الحيوية</div>', unsafe_allow_html=True)
metric = st.selectbox(
    "المؤشر المراد رسمه",
    list(METRIC_LABELS),
    format_func=lambda key: METRIC_LABELS[key],
)
frame["timestamp"] = pd.to_datetime(frame["timestamp"], utc=True)
figure = px.line(
    frame, x="timestamp", y=metric, markers=True,
    title=f"{METRIC_LABELS[metric]} — {patient_id}",
    labels={"timestamp": "الوقت (UTC)", metric: METRIC_LABELS[metric]},
)
style_figure(figure)
st.plotly_chart(figure, use_container_width=True)
st.download_button(
    "تنزيل سجل المريض CSV",
    data=display.to_csv(index=False).encode("utf-8-sig"),
    file_name=f"{patient_id.lower()}_readings.csv",
    mime="text/csv",
)
