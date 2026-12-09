"""نقطة تشغيل تطبيق نظام مراقبة المرضى RT-PMS."""

import time

import pandas as pd
import plotly.express as px
import streamlit as st

from analytics.anomalies import describe_trend, detect_anomalies

from alerts.rules import evaluate_readings
from config.settings import SETTINGS
from database.storage import (
    get_patient_ids,
    get_recent_alerts,
    get_recent_performance_metrics,
    get_recent_readings,
    init_database,
    save_performance_metric,
    save_snapshot,
)
from simulation.engine import SimulationEngine
from ui.presentation import apply_rtl, translate_alerts, style_figure


st.set_page_config(
    page_title="RT-PMS | نظام مراقبة المرضى",
    page_icon="🩺",
    layout="wide",
)

apply_rtl()

st.sidebar.markdown(
    """
    <div style="padding:18px 8px 20px;text-align:center">
      <div style="font-size:2rem">✚</div>
      <div style="font-size:1.45rem;font-weight:800;letter-spacing:1px;color:#eaf6ff">RT-PMS</div>
      <div style="font-size:.78rem;color:#91a9bf;margin-top:4px">REAL-TIME PATIENT MONITORING</div>
      <div style="height:1px;background:rgba(148,163,184,.16);margin:18px 8px 10px"></div>
      <div style="font-size:.82rem;color:#b8c9d9">نظام مراقبة المرضى</div>
      <div style="font-size:.72rem;color:#28c997;margin-top:8px">● وضع المحاكاة المحلية</div>
    </div>
    """,
    unsafe_allow_html=True,
)
st.sidebar.caption("منصة أكاديمية لعرض البيانات الاصطناعية وتحليلها.")

st.markdown(
    """
    <section class="rt-hero">
      <div class="rt-kicker">REAL-TIME MONITORING PLATFORM</div>
      <div class="rt-hero-title">لوحة المراقبة الذكية</div>
      <div class="rt-hero-sub">متابعة لحظية للقراءات الافتراضية، التنبيهات، وتحليل أداء النظام من واجهة موحدة.</div>
      <span class="rt-chip">● النظام يعمل محلياً</span>
      <span class="rt-chip">تحديث كل ثانيتين</span>
      <span class="rt-chip">10 مرضى افتراضيين</span>
    </section>
    """,
    unsafe_allow_html=True,
)
st.warning(
    "تنبيه أكاديمي: هذه محاكاة تعليمية ببيانات اصطناعية فقط، وليست جهازاً طبياً أو أداة تشخيص، "
    "ولا يجوز استخدامها لاتخاذ قرارات تخص مرضى حقيقيين."
)

init_database()

if "simulation_engine" not in st.session_state:
    st.session_state.simulation_engine = SimulationEngine()


@st.fragment(run_every=SETTINGS.update_interval_seconds)
def monitoring_panel() -> None:
    """تحديث القراءات وتقييم التنبيهات وحفظ كل دورة محاكاة."""
    cycle_started = time.perf_counter()
    simulation_started = time.perf_counter()
    readings = st.session_state.simulation_engine.step()
    simulation_ms = (time.perf_counter() - simulation_started) * 1000

    alert_started = time.perf_counter()
    current_alerts = evaluate_readings(readings)
    alert_ms = (time.perf_counter() - alert_started) * 1000

    storage_started = time.perf_counter()
    save_snapshot(readings, [alert.to_dict() for alert in current_alerts])
    storage_ms = (time.perf_counter() - storage_started) * 1000
    cycle_ms = (time.perf_counter() - cycle_started) * 1000
    save_performance_metric(
        {
            "timestamp": readings[0]["timestamp"],
            "cycle_duration_ms": cycle_ms,
            "simulation_duration_ms": simulation_ms,
            "alert_duration_ms": alert_ms,
            "storage_duration_ms": storage_ms,
            "readings_count": len(readings),
            "alerts_count": len(current_alerts),
        }
    )

    frame = pd.DataFrame(readings)
    critical_count = sum(alert.severity == "CRITICAL" for alert in current_alerts)
    warning_count = sum(alert.severity == "WARNING" for alert in current_alerts)

    patient_status = {}
    for alert in current_alerts:
        previous = patient_status.get(alert.patient_id, "OK")
        if alert.severity == "CRITICAL" or previous == "CRITICAL":
            patient_status[alert.patient_id] = "CRITICAL"
        elif alert.severity == "WARNING" or previous == "WARNING":
            patient_status[alert.patient_id] = "WARNING"
        else:
            patient_status[alert.patient_id] = "OK"

    critical_patients = sum(state == "CRITICAL" for state in patient_status.values())
    warning_patients = sum(state == "WARNING" for state in patient_status.values())
    stable_patients = len(frame) - critical_patients - warning_patients
    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("المرضى الافتراضيون", len(frame))
    col2.metric("مستقرون", stable_patients)
    col3.metric("بحالة تحذير", warning_patients)
    col4.metric("بحالة حرجة", critical_patients)
    col5.metric("فترة التحديث", f"{SETTINGS.update_interval_seconds} ثانية")

    st.markdown('<div class="rt-section">المراقبة المباشرة للمرضى</div>', unsafe_allow_html=True)

    metric_specs = [
        ("heart_rate", "نبض القلب", "نبضة/د", 0),
        ("spo2", "تشبع الأكسجين", "%", 1),
        ("temperature", "درجة الحرارة", "°م", 1),
        ("respiratory_rate", "معدل التنفس", "/د", 0),
    ]
    card_columns = st.columns(2)
    for index, (_, patient) in enumerate(frame.iterrows()):
        state = patient_status.get(patient["patient_id"], "OK")
        state_class, state_label = {
            "OK": ("rt-status-ok", "مستقر ضمن حدود المحاكاة"),
            "WARNING": ("rt-status-warn", "تحذير"),
            "CRITICAL": ("rt-status-critical", "تنبيه حرج"),
        }[state]
        vitals_html = "".join(
            f'<div class="rt-vital"><div class="rt-vital-label">{label}</div>'
            f'<div class="rt-vital-value">{float(patient[key]):.{digits}f}'
            f'<span class="rt-vital-unit">{unit}</span></div></div>'
            for key, label, unit, digits in metric_specs
        )
        card_html = (
            f'<div class="rt-patient-card"><div class="rt-patient-top">'
            f'<div><div class="rt-patient-name">{patient["display_name"]}</div>'
            f'<div class="rt-patient-id">{patient["patient_id"]}</div></div>'
            f'<span class="rt-status {state_class}">{state_label}</span></div>'
            f'<div class="rt-vitals">{vitals_html}</div></div>'
        )
        with card_columns[index % 2]:
            st.markdown(card_html, unsafe_allow_html=True)

    st.markdown('<div class="rt-section">التنبيهات الحالية</div>', unsafe_allow_html=True)
    if current_alerts:
        st.dataframe(
            translate_alerts([alert.to_dict() for alert in current_alerts]),
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.success("لا توجد قراءات خارج المجالات المحددة في هذه الدورة.")

    st.markdown('<div class="rt-section">سجل التنبيهات المحفوظ</div>', unsafe_allow_html=True)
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
    st.caption(f"زمن معالجة الدورة الحالية: {cycle_ms:.3f} مللي ثانية")


monitoring_panel()

st.divider()
st.markdown('<div class="rt-section">مراقبة أداء النظام</div>', unsafe_allow_html=True)
performance_history = get_recent_performance_metrics(limit=100)
if performance_history:
    performance_frame = pd.DataFrame(performance_history)
    average_cycle = performance_frame["cycle_duration_ms"].mean()
    maximum_cycle = performance_frame["cycle_duration_ms"].max()
    average_alert = performance_frame["alert_duration_ms"].mean()
    perf_col1, perf_col2, perf_col3 = st.columns(3)
    perf_col1.metric("متوسط زمن الدورة", f"{average_cycle:.3f} مللي ثانية")
    perf_col2.metric("أعلى زمن دورة مسجل", f"{maximum_cycle:.3f} مللي ثانية")
    perf_col3.metric("متوسط زمن فحص التنبيهات", f"{average_alert:.3f} مللي ثانية")
    performance_chart = px.line(
        performance_frame,
        x="timestamp",
        y="cycle_duration_ms",
        title="زمن معالجة دورة المراقبة عبر الزمن",
        labels={"timestamp": "الوقت (UTC)", "cycle_duration_ms": "الزمن (مللي ثانية)"},
    )
    style_figure(performance_chart)
    st.plotly_chart(performance_chart, use_container_width=True)
    performance_export = performance_frame.drop(columns=["id"], errors="ignore")
    st.download_button(
        "تنزيل قياسات أداء النظام بصيغة CSV",
        data=performance_export.to_csv(index=False).encode("utf-8-sig"),
        file_name="rt_pms_performance.csv",
        mime="text/csv",
    )
else:
    st.info("ستظهر قياسات الأداء بعد بدء دورات المحاكاة.")

st.divider()
st.markdown('<div class="rt-section">السجل التاريخي وتحليل المؤشرات</div>', unsafe_allow_html=True)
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
        style_figure(chart)
        st.plotly_chart(chart, use_container_width=True)

        values = history_frame[selected_metric].astype(float).tolist()
        trend = describe_trend(values)
        trend_labels = {
            "increasing": "اتجاه تصاعدي",
            "decreasing": "اتجاه تنازلي",
            "stable": "اتجاه مستقر",
            "insufficient_data": "بيانات غير كافية للتحليل",
        }
        st.markdown('<div class="rt-section">تحليل اتجاه المؤشر</div>', unsafe_allow_html=True)
        if trend["direction"] == "insufficient_data":
            st.info("نحتاج إلى أربع قراءات على الأقل لتحليل الاتجاه.")
        else:
            st.metric(
                "الاتجاه العام",
                trend_labels[str(trend["direction"])],
                delta=f"التغير بين متوسط النصفين: {trend['change']}",
            )

        anomalies = detect_anomalies(values)
        st.markdown('<div class="rt-section">اكتشاف القراءات غير المعتادة</div>', unsafe_allow_html=True)
        if anomalies:
            anomaly_rows = []
            for anomaly in anomalies:
                index = int(anomaly["index"])
                anomaly_rows.append(
                    {
                        "وقت القراءة": str(history_frame.iloc[index]["timestamp"]),
                        "قيمة القراءة": anomaly["value"],
                        "درجة الابتعاد الإحصائي": round(float(anomaly["score"]), 2),
                    }
                )
            st.dataframe(pd.DataFrame(anomaly_rows), use_container_width=True, hide_index=True)
            st.caption("هذا كشف إحصائي تعليمي للقيم البعيدة عن نمط السلسلة، وليس تشخيصاً طبياً.")
        elif len(values) < 10:
            st.info("نحتاج إلى عشر قراءات على الأقل قبل فحص القيم غير المعتادة.")
        else:
            st.success("لم تُكتشف قيم شاذة إحصائياً ضمن القراءات المعروضة.")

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
