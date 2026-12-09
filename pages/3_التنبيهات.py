"""صفحة مركز التنبيهات."""

import pandas as pd
import streamlit as st

from database.storage import get_recent_alerts, init_database
from ui.presentation import translate_alerts, apply_rtl, page_header

st.set_page_config(page_title="مركز التنبيهات | RT-PMS", page_icon="🔔", layout="wide")
apply_rtl()
init_database()
page_header("مركز التنبيهات", "متابعة سجل التحذيرات والتنبيهات الناتجة عن المحاكاة.", "ALERT MANAGEMENT")

severity = st.radio("تصفية حسب مستوى الخطورة", ["الكل", "تحذير", "حرج"], horizontal=True)
limit = st.slider("عدد السجلات المعروضة", min_value=20, max_value=500, value=100, step=20)
alerts = get_recent_alerts(limit=limit)
if not alerts:
    st.info("لا توجد تنبيهات محفوظة حتى الآن.")
    st.stop()

frame = translate_alerts(alerts)
if severity != "الكل":
    frame = frame[frame["مستوى الخطورة"] == severity]

critical = int((frame["مستوى الخطورة"] == "حرج").sum())
warning = int((frame["مستوى الخطورة"] == "تحذير").sum())
a, b, c = st.columns(3)
a.metric("إجمالي التنبيهات", len(frame))
b.metric("تنبيهات حرجة", critical)
c.metric("تحذيرات", warning)
st.dataframe(frame.drop(columns=["id"], errors="ignore"), use_container_width=True, hide_index=True)
st.download_button(
    "تصدير سجل التنبيهات CSV",
    data=frame.to_csv(index=False).encode("utf-8-sig"),
    file_name="rt_pms_alerts.csv",
    mime="text/csv",
)
st.caption("حدود التنبيه تعليمية ثابتة وليست إرشادات سريرية.")
