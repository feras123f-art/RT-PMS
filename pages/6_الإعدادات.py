"""صفحة إعدادات ومعلومات المحاكاة."""

import streamlit as st

from alerts.rules import RULES
from config.settings import SETTINGS, VITAL_RANGES
from database.storage import init_database
from ui.presentation import apply_rtl, page_header

st.set_page_config(page_title="إعدادات النظام | RT-PMS", page_icon="🛠️", layout="wide")
apply_rtl()
init_database()
page_header("إعدادات النظام", "مرجع إعدادات المحاكاة وحدود المؤشرات وقواعد التنبيه التعليمية.", "SYSTEM CONFIGURATION")

a, b, c = st.columns(3)
a.metric("عدد المرضى", SETTINGS.patient_count)
b.metric("فترة التحديث", f"{SETTINGS.update_interval_seconds} ثانية")
c.metric("حد السجل التاريخي", SETTINGS.history_limit)

st.markdown('<div class="rt-section">مجالات المؤشرات الحيوية</div>', unsafe_allow_html=True)
labels = {
    "heart_rate": ("نبض القلب", "نبضة/دقيقة"),
    "spo2": ("تشبع الأكسجين", "%"),
    "temperature": ("درجة الحرارة", "°م"),
    "respiratory_rate": ("معدل التنفس", "مرة/دقيقة"),
}
for key, (label, unit) in labels.items():
    low, high = VITAL_RANGES[key]
    st.write(f"**{label}:** {low} – {high} {unit}")

st.markdown('<div class="rt-section">قواعد التنبيه التعليمية</div>', unsafe_allow_html=True)
rows = []
for key, label, unit, warning_low, warning_high, critical_low, critical_high in RULES:
    rows.append(
        {
            "المؤشر": labels[key][0],
            "تحذير أقل من": warning_low,
            "تحذير أعلى من": warning_high,
            "حرج أقل من": critical_low,
            "حرج أعلى من": critical_high,
            "الوحدة": unit,
        }
    )
st.dataframe(rows, use_container_width=True, hide_index=True)

st.warning(
    "هذه الإعدادات للعرض والتوثيق في النسخة الحالية. حدود التنبيه تعليمية وليست طبية، "
    "ولا يجوز استخدامها لمراقبة مرضى حقيقيين أو اتخاذ قرارات علاجية."
)
st.info("قاعدة البيانات محلية: data/rt_pms.sqlite3. لا تُرفع القراءات إلى GitHub.")
