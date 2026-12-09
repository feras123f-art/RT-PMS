"""صفحة مراقبة أداء النظام."""

import pandas as pd
import plotly.express as px
import streamlit as st

from database.storage import get_recent_performance_metrics, init_database
from ui.presentation import apply_rtl, page_header, style_figure

st.set_page_config(page_title="أداء النظام | RT-PMS", page_icon="⚙️", layout="wide")
apply_rtl()
init_database()
page_header(
    "مركز مراقبة الأداء",
    "تحليل زمن دورة المحاكاة ومقارنة مكونات المعالجة والتخزين.",
    "SYSTEM PERFORMANCE / TELEMETRY",
)

limit = st.slider("عدد القياسات المعروضة", min_value=20, max_value=1000, value=200, step=20)
records = get_recent_performance_metrics(limit=limit)
if not records:
    st.info("ستظهر القياسات بعد تشغيل دورات المحاكاة من الصفحة الرئيسية.")
    st.stop()

frame = pd.DataFrame(records)
cycle = frame["cycle_duration_ms"].astype(float)
p95 = float(cycle.quantile(0.95))
median = float(cycle.median())

st.markdown('<div class="rt-section">مؤشرات الأداء الرئيسية</div>', unsafe_allow_html=True)
a, b, c, d, e = st.columns(5)
a.metric("متوسط زمن الدورة", f"{cycle.mean():.3f} ms")
b.metric("الوسيط", f"{median:.3f} ms")
c.metric("المئين 95", f"{p95:.3f} ms")
d.metric("أعلى زمن مسجل", f"{cycle.max():.3f} ms")
e.metric("عدد الدورات", f"{len(frame):,}")

st.markdown('<div class="rt-section">تغير زمن الدورة عبر الزمن</div>', unsafe_allow_html=True)
chart = px.line(
    frame,
    x="timestamp",
    y="cycle_duration_ms",
    markers=True,
    title="زمن دورة المعالجة",
    labels={"timestamp": "الوقت (UTC)", "cycle_duration_ms": "الزمن (مللي ثانية)"},
)
chart.add_hline(
    y=p95,
    line_dash="dot",
    annotation_text=f"P95: {p95:.3f} ms",
    annotation_position="top right",
)
style_figure(chart)
st.plotly_chart(chart, use_container_width=True)

st.markdown('<div class="rt-section">مقارنة مكونات دورة المعالجة</div>', unsafe_allow_html=True)
component_columns = {
    "simulation_duration_ms": "المحاكاة",
    "alert_duration_ms": "تقييم التنبيهات",
    "storage_duration_ms": "التخزين",
}
component_frame = frame[list(component_columns)].rename(columns=component_columns)
component_summary = (
    component_frame.mean()
    .rename_axis("المكوّن")
    .reset_index(name="متوسط الزمن (ms)")
    .sort_values("متوسط الزمن (ms)", ascending=True)
)
component_chart = px.bar(
    component_summary,
    x="متوسط الزمن (ms)",
    y="المكوّن",
    orientation="h",
    text_auto=".3f",
    title="متوسط زمن التنفيذ لكل مكوّن",
    labels={"متوسط الزمن (ms)": "الزمن (مللي ثانية)", "المكوّن": ""},
)
style_figure(component_chart)
st.plotly_chart(component_chart, use_container_width=True)

st.markdown('<div class="rt-section">تفصيل المكونات عبر الزمن</div>', unsafe_allow_html=True)
long_components = frame[["timestamp", *component_columns]].melt(
    id_vars="timestamp",
    var_name="component",
    value_name="duration_ms",
)
long_components["component"] = long_components["component"].map(component_columns)
trend_chart = px.line(
    long_components,
    x="timestamp",
    y="duration_ms",
    color="component",
    title="زمن المحاكاة والتنبيهات والتخزين",
    labels={
        "timestamp": "الوقت (UTC)",
        "duration_ms": "الزمن (مللي ثانية)",
        "component": "المكوّن",
    },
)
style_figure(trend_chart)
st.plotly_chart(trend_chart, use_container_width=True)

st.markdown('<div class="rt-section">سجل قياسات الأداء</div>', unsafe_allow_html=True)
display = frame.drop(columns=["id"], errors="ignore").rename(
    columns={
        "timestamp": "وقت القياس",
        "cycle_duration_ms": "زمن الدورة (ms)",
        "simulation_duration_ms": "زمن المحاكاة (ms)",
        "alert_duration_ms": "زمن تقييم التنبيهات (ms)",
        "storage_duration_ms": "زمن التخزين (ms)",
        "readings_count": "عدد القراءات",
        "alerts_count": "عدد التنبيهات",
    }
)
st.dataframe(display, use_container_width=True, hide_index=True)
st.download_button(
    "تصدير قياسات الأداء CSV",
    data=display.to_csv(index=False).encode("utf-8-sig"),
    file_name="rt_pms_performance.csv",
    mime="text/csv",
)
st.caption(
    "المئين 95 يوضح أن 95% من القياسات تقع عند هذه القيمة أو دونها. "
    "زمن الدورة المسجل لا يتضمن زمن كتابة سجل قياس الأداء نفسه."
)
st.caption(
    "هذه قياسات تجريبية لبيئة التشغيل الحالية، ولا تمثل ضماناً لزمن استجابة حتمي "
    "أو نظام Hard Real-Time."
)
