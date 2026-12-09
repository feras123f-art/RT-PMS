"""صفحة مركز التنبيهات."""

import pandas as pd
import plotly.express as px
import streamlit as st

from database.storage import get_recent_alerts, init_database
from ui.presentation import translate_alerts, apply_rtl, page_header, style_figure

st.set_page_config(page_title="مركز التنبيهات | RT-PMS", page_icon="🔔", layout="wide")
apply_rtl()
init_database()
page_header(
    "مركز التنبيهات",
    "مركز موحد لمراجعة التحذيرات والتنبيهات الحرجة وفرزها حسب المريض ومستوى الخطورة.",
    "ALERT INTELLIGENCE CENTER",
)

limit = st.slider("عدد السجلات المطلوب استعراضها", min_value=20, max_value=500, value=100, step=20)
alerts = get_recent_alerts(limit=limit)
if not alerts:
    st.info("لا توجد تنبيهات محفوظة حتى الآن. ستظهر التنبيهات تلقائياً عند خروج قراءة اصطناعية عن الحدود التعليمية.")
    st.stop()

frame = translate_alerts(alerts)
frame["وقت التنبيه"] = pd.to_datetime(frame["وقت التنبيه"], errors="coerce", utc=True)
total = len(frame)
critical_total = int((frame["مستوى الخطورة"] == "حرج").sum())
warning_total = int((frame["مستوى الخطورة"] == "تحذير").sum())
patients_total = int(frame["رقم المريض"].nunique())

st.markdown('<div class="rt-section">ملخص التنبيهات</div>', unsafe_allow_html=True)
c1, c2, c3, c4 = st.columns(4)
c1.metric("إجمالي التنبيهات", total)
c2.metric("تنبيهات حرجة", critical_total)
c3.metric("تحذيرات", warning_total)
c4.metric("مرضى لديهم تنبيه", patients_total)

chart_col, summary_col = st.columns([1.05, 1])
with chart_col:
    st.markdown('<div class="rt-section">توزيع مستويات الخطورة</div>', unsafe_allow_html=True)
    severity_counts = frame["مستوى الخطورة"].value_counts().rename_axis("المستوى").reset_index(name="العدد")
    if not severity_counts.empty:
        fig = px.pie(
            severity_counts, names="المستوى", values="العدد", hole=0.68,
            color="المستوى",
            color_discrete_map={"حرج": "#ff6577", "تحذير": "#f5b84b"},
        )
        fig.update_traces(textposition="outside", textinfo="label+percent")
        style_figure(fig)
        st.plotly_chart(fig, use_container_width=True)
with summary_col:
    st.markdown('<div class="rt-section">أكثر المؤشرات تكراراً</div>', unsafe_allow_html=True)
    metric_counts = frame["المؤشر الحيوي"].value_counts().rename_axis("المؤشر").reset_index(name="عدد التنبيهات")
    if not metric_counts.empty:
        st.dataframe(metric_counts, use_container_width=True, hide_index=True)
    patient_counts = frame["رقم المريض"].value_counts().head(5).rename_axis("المريض").reset_index(name="عدد التنبيهات")
    st.caption("أكثر خمسة مرضى ظهوراً في سجل التنبيهات المعروض.")
    st.dataframe(patient_counts, use_container_width=True, hide_index=True)

st.markdown('<div class="rt-section">استعراض وتصفية السجل</div>', unsafe_allow_html=True)
f1, f2, f3 = st.columns([1, 1, 1.2])
with f1:
    severity_filter = st.selectbox("مستوى الخطورة", ["الكل", "حرج", "تحذير"])
with f2:
    patient_options = ["كل المرضى"] + sorted(frame["رقم المريض"].dropna().unique().tolist())
    patient_filter = st.selectbox("المريض", patient_options)
with f3:
    metric_options = ["كل المؤشرات"] + sorted(frame["المؤشر الحيوي"].dropna().unique().tolist())
    metric_filter = st.selectbox("المؤشر الحيوي", metric_options)

filtered = frame.copy()
if severity_filter != "الكل":
    filtered = filtered[filtered["مستوى الخطورة"] == severity_filter]
if patient_filter != "كل المرضى":
    filtered = filtered[filtered["رقم المريض"] == patient_filter]
if metric_filter != "كل المؤشرات":
    filtered = filtered[filtered["المؤشر الحيوي"] == metric_filter]

st.caption(f"يعرض حالياً {len(filtered)} من أصل {total} تنبيه ضمن آخر {limit} سجلاً.")
if not filtered.empty:
    filtered = filtered.sort_values("وقت التنبيه", ascending=False)
    display = filtered.drop(columns=["id"], errors="ignore").copy()
    display["وقت التنبيه"] = display["وقت التنبيه"].dt.strftime("%Y-%m-%d %H:%M:%S UTC")
    st.dataframe(display, use_container_width=True, hide_index=True)
    st.download_button(
        "تصدير النتائج المفلترة CSV",
        data=display.to_csv(index=False).encode("utf-8-sig"),
        file_name="rt_pms_filtered_alerts.csv",
        mime="text/csv",
    )
else:
    st.info("لا توجد نتائج تطابق خيارات التصفية الحالية.")

st.warning(
    "تنبيه أكاديمي: مستويات وحدود التنبيه مخصصة لمحاكاة بيانات اصطناعية فقط، "
    "وليست إرشادات سريرية أو وسيلة لاتخاذ قرارات تخص مرضى حقيقيين."
)
