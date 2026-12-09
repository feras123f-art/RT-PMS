"""RT-PMS application entry point."""

import pandas as pd
import streamlit as st

from config.settings import SETTINGS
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

if "simulation_engine" not in st.session_state:
    st.session_state.simulation_engine = SimulationEngine()
if "latest_readings" not in st.session_state:
    st.session_state.latest_readings = st.session_state.simulation_engine.step()


@st.fragment(run_every=SETTINGS.update_interval_seconds)
def monitoring_panel() -> None:
    """Refresh the simulated readings periodically in the dashboard."""
    readings = st.session_state.simulation_engine.step()
    st.session_state.latest_readings = readings
    frame = pd.DataFrame(readings)

    col1, col2, col3 = st.columns(3)
    col1.metric("Simulated patients", len(frame))
    col2.metric("Update interval", f"{SETTINGS.update_interval_seconds} sec")
    col3.metric("Data source", "Synthetic")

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
    st.caption(f"Latest simulated update (UTC): {frame['timestamp'].iloc[0]}")


monitoring_panel()
