"""صفحة مراقبة أداء النظام."""

import pandas as pd
import plotly.express as px
import streamlit as st

from database.storage import get_recent_performance_metrics, init_database

apply_rtl()
init_database()
st.title("⚙️ أداء النظام")
st.caption("قياسات زمن تنفيذ مكونات دورة المحاكاة.")

limit = st.slider("عدد القياسات", min_value=20, max_value=1000, value=200, step=20)
records = get_recent_performance_metrics(limit=limit)
if not records:
    st.info("ستظهر القياسات بعد تشغيل دورات المحاكاة من الصفحة الرئيسية.")
    st.stop()

frame = pd.DataFrame(records)
a, b, c, d = st.columns(4)
a.metric("متوسط زمن الدورة", f"{frame['cycle_duration_ms'].mean():.3f} ms")
b.metric("أعلى زمن دورة", f"{frame['cycle_duration_ms'].max():.3f} ms")
c.metric("متوسط زمن المحاكاة", f"{frame['simulation_duration_ms'].mean():.3f} ms")
d.metric("متوسط زمن التخزين", f"{frame['storage_duration_ms'].mean():.3f} ms")

chart = px.line(
    frame, x="timestamp", y="cycle_duration_ms", markers=True,
    title="زمن دورة المعالجة عبر الزمن",
    labels={"timestamp": "الوقت (UTC)", "cycle_duration_ms": "الزمن (مللي ثانية)"},
)
st.plotly_chart(chart, use_container_width=True)

components = frame[
    ["simulation_duration_ms", "alert_duration_ms", "storage_duration_ms"]
].mean().rename(
    {
        "simulation_duration_ms": "المحاكاة",
        "alert_duration_ms": "تقييم التنبيهات",
        "storage_duration_ms": "التخزين",
    }
).rename_axis("المكوّن").reset_index(name="متوسط الزمن (ms)")
st.subheader("متوسط زمن المكونات")
st.bar_chart(components, x="المكوّن", y="متوسط الزمن (ms)")
st.dataframe(frame.drop(columns=["id"], errors="ignore"), use_container_width=True, hide_index=True)
st.download_button(
    "تصدير قياسات الأداء CSV",
    data=frame.drop(columns=["id"], errors="ignore").to_csv(index=False).encode("utf-8-sig"),
    file_name="rt_pms_performance.csv",
    mime="text/csv",
)
st.caption("زمن الدورة المسجل لا يتضمن زمن كتابة سجل قياس الأداء نفسه.")
