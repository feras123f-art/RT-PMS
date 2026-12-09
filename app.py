"""نقطة تشغيل تطبيق نظام مراقبة المرضى RT-PMS."""

import pandas as pd
import plotly.express as px
import streamlit as st

from alerts.rules import evaluate_readings
from config.settings import SETTINGS
from database.storage import (
    get_patient_ids,
    get_recent_alerts,
    get_recent_readings,
    init_database,
    save_snapshot,
)
from simulation.engine import SimulationEngine


st.set_page_config(
    page_title="RT-PMS | نظام مراقبة المرضى",
    page_icon="🩺",
    layout="wide",
)

# تنسيق اتجاه الصفحة إلى اليمين لدعم اللغة العربية.
st.markdown(
    """
    <style>
    html, body, [class*="css"] { direction: rtl; text-align: right; }
    [data-testid="stAppViewContainer"] { direction: rtl; }
    [data-testid="stMarkdownContainer"] { text-align: right; }
    div[data-testid="stMetric"] { direction: rtl; text-align: right; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("🩺 نظام مراقبة المرضى في الزمن الحقيقي")
st.caption("RT-PMS | محاكاة تعليمية محلية باستخدام بيانات اصطناعية")
st.warning(
    "تنبيه: هذا المشروع محاكاة أكاديمية تعليمية، وليس جهازاً طبياً أو أداة تشخيص. "
    "لا يجوز استخدامه لاتخاذ قرارات تتعلق بعلاج مرضى حقيقيين."
)

init_database()

if "simulation_engine" not in st.session_state:
    st.session_state.simulation_engine = SimulationEngine()


def translate_alerts(alerts: list[dict]) -> pd.DataFrame:
    """تحويل رموز التنبيهات إلى تسميات عربية للعرض فقط."""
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
    frame["تفاصيل التنبيه"] = frame["تفاصيل التنبيه"].replace(
        {
            r"Heart rate is below the configured range": "نبض القلب أقل من المجال المحدد",
            r"Heart rate is above the configured range": "نبض القلب أعلى من المجال المحدد",
            r"SpO₂ is below the configured range": "تشبع الأكسجين أقل من المجال المحدد",
            r"SpO₂ is above the configured range": "تشبع الأكسجين أعلى من المجال المحدد",
            r"Temperature is below the configured range": "درجة الحرارة أقل من المجال المحدد",
            r"Temperature is above the configured range": "درجة الحرارة أعلى من المجال المحدد",
            r"Respiratory rate is below the configured range": "معدل التنفس أقل من المجال المحدد",
            r"Respiratory rate is above the configured range": "معدل التنفس أعلى من المجال المحدد",
        },
        regex=True,
    )
    return frame


@st.fragment(run_every=SETTINGS.update_interval_seconds)
def monitoring_panel() -> None:
    """تحديث القراءات وتقييم التنبيهات وحفظ كل دورة محاكاة."""
    readings = st.session_state.simulation_engine.step()
    current_alerts = evaluate_readings(readings)

    save_snapshot(readings, [alert.to_dict() for alert in current_alerts])

    frame = pd.DataFrame(readings)
    critical_count = sum(alert.severity == "CRITICAL" for alert in current_alerts)
    warning_count = sum(alert.severity == "WARNING" for alert in current_alerts)

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("عدد المرضى الافتراضيين", len(frame))
    col2.metric("فترة التحديث", f"{SETTINGS.update_interval_seconds} ثانية")
    col3.metric("التحذيرات الحالية", warning_count)
    col4.metric("التنبيهات الحرجة الحالية", critical_count)

    st.subheader("المراقبة المباشرة للمرضى")
    overview = frame[
        [
            "patient_id",
            "display_name",
            "heart_rate",
            "spo2",
            "temperature",
            "respiratory_rate",
        ]
    ].rename(
        columns={
            "patient_id": "رقم المريض",
            "display_name": "اسم المريض",
            "heart_rate": "نبض القلب (نبضة/دقيقة)",
            "spo2": "تشبع الأكسجين (%)",
            "temperature": "درجة الحرارة (°م)",
            "respiratory_rate": "معدل التنفس (مرة/دقيقة)",
        }
    )
    st.dataframe(overview, use_container_width=True, hide_index=True)

    st.subheader("التنبيهات الحالية")
    if current_alerts:
        st.dataframe(
            translate_alerts([alert.to_dict() for alert in current_alerts]),
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.success("لا توجد قراءات خارج المجالات المحددة في هذه الدورة.")

    st.subheader("سجل التنبيهات المحفوظ")
    history = get_recent_alerts(limit=100)
    if history:
        st.dataframe(
            translate_alerts(history).drop(columns=["id"], errors="ignore"),
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.info("لم يتم تسجيل أي تنبيه حتى الآن.")

    st.caption(f"وقت آخر تحديث (UTC): {frame['timestamp'].iloc[0]}")


monitoring_panel()

st.divider()
st.header("السجل التاريخي وتحليل المؤشرات")
st.caption("تعتمد الرسوم البيانية على القراءات المحفوظة في قاعدة بيانات SQLite المحلية.")

patient_ids = get_patient_ids()
if not patient_ids:
    st.info("بانتظار حفظ أول مجموعة من قراءات المحاكاة.")
else:
    selected_patient = st.selectbox("اختر المريض", patient_ids)
    metric_options = {
        "نبض القلب (نبضة/دقيقة)": "heart_rate",
        "تشبع الأكسجين (%)": "spo2",
        "درجة الحرارة (°م)": "temperature",
        "معدل التنفس (مرة/دقيقة)": "respiratory_rate",
    }
    selected_metric_label = st.selectbox(
        "اختر المؤشر الحيوي",
        list(metric_options.keys()),
    )
    selected_metric = metric_options[selected_metric_label]

    patient_history = get_recent_readings(
        limit=SETTINGS.history_limit,
        patient_id=selected_patient,
    )
    history_frame = pd.DataFrame(patient_history)

    if not history_frame.empty:
        history_frame["timestamp"] = pd.to_datetime(
            history_frame["timestamp"], utc=True
        )
        chart = px.line(
            history_frame,
            x="timestamp",
            y=selected_metric,
            markers=True,
            title=f"{selected_metric_label} — {selected_patient}",
            labels={
                "timestamp": "الوقت (UTC)",
                selected_metric: selected_metric_label,
            },
        )
        chart.update_layout(
            margin=dict(l=20, r=20, t=55, b=20),
            hovermode="x unified",
            font=dict(family="Arial"),
        )
        st.plotly_chart(chart, use_container_width=True)

        export_frame = history_frame.drop(columns=["id"], errors="ignore").rename(
            columns={
                "timestamp": "وقت القراءة",
                "patient_id": "رقم المريض",
                "display_name": "اسم المريض",
                "heart_rate": "نبض القلب",
                "spo2": "تشبع الأكسجين",
                "temperature": "درجة الحرارة",
                "respiratory_rate": "معدل التنفس",
            }
        )
        csv_data = export_frame.to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            label="تنزيل قراءات هذا المريض بصيغة CSV",
            data=csv_data,
            file_name=f"{selected_patient.lower()}_readings.csv",
            mime="text/csv",
        )
        st.caption(
            f"يعرض النظام أحدث {len(history_frame)} قراءة محفوظة للمريض {selected_patient}."
        )
    else:
        st.info("لا توجد قراءات تاريخية محفوظة لهذا المريض حتى الآن.")

st.caption("قاعدة البيانات المحلية: data/rt_pms.sqlite3 | جميع البيانات اصطناعية وتعليمية.")
