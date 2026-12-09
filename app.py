"""RT-PMS application entry point."""

import pandas as pd
import streamlit as st

from alerts.rules import evaluate_readings
from config.settings import SETTINGS
from database.storage import get_recent_alerts, init_database, save_snapshot
from simulation.engine import SimulationEngine


st.set_page_config(
    page_title="RT-PMS | Patient Monitoring",
    page_icon="🩺",
    layout="wide",
)

st.title("RT-PMS — Patient Monitoring System")
st.caption("Educational real-time simulation • Synthetic data only")
st.warning(
    "This is an academic simulation, not a medical device or diagnostic system. "
    "Do not use it to make real patient-care decisions."
)

init_database()

if "simulation_engine" not in st.session_state:
    st.session_state.simulation_engine = SimulationEngine()
if "latest_readings" not in st.session_state:
    st.session_state.latest_readings = st.session_state.simulation_engine.step()


@st.fragment(run_every=SETTINGS.update_interval_seconds)
def monitoring_panel() -> None:
    """Refresh readings, evaluate alerts, and persist each simulation cycle."""
    readings = st.session_state.simulation_engine.step()
    st.session_state.latest_readings = readings
    current_alerts = evaluate_readings(readings)

    save_snapshot(
        readings,
        [alert.to_dict() for alert in current_alerts],
    )

    frame = pd.DataFrame(readings)
    critical_count = sum(alert.severity == "CRITICAL" for alert in current_alerts)
    warning_count = sum(alert.severity == "WARNING" for alert in current_alerts)

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Simulated patients", len(frame))
    col2.metric("Update interval", f"{SETTINGS.update_interval_seconds} sec")
    col3.metric("Warnings now", warning_count)
    col4.metric("Critical alerts now", critical_count)

    st.subheader("Live patient overview")
    st.dataframe(
        frame[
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
                "patient_id": "Patient ID",
                "display_name": "Patient",
                "heart_rate": "Heart rate (bpm)",
                "spo2": "SpO₂ (%)",
                "temperature": "Temperature (°C)",
                "respiratory_rate": "Respiratory rate (/min)",
            }
        ),
        use_container_width=True,
        hide_index=True,
    )

    st.subheader("Current alerts")
    if current_alerts:
        alert_frame = pd.DataFrame([alert.to_dict() for alert in current_alerts])
        st.dataframe(alert_frame, use_container_width=True, hide_index=True)
    else:
        st.success("No values outside the configured demonstration ranges in this update.")

    st.subheader("Persisted alert history")
    history = get_recent_alerts(limit=100)
    if history:
        history_frame = pd.DataFrame(history)
        st.dataframe(
            history_frame.drop(columns=["id"], errors="ignore"),
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.info("No alerts have been recorded yet.")

    st.caption(f"Latest simulated update (UTC): {frame['timestamp'].iloc[0]}")
    st.caption("Readings and alerts are stored locally in data/rt_pms.sqlite3.")


monitoring_panel()
