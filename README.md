# RT-PMS — Real-Time Patient Monitoring System

An educational, local-first simulation of a real-time patient monitoring system.

## Project status

**Phase 1 — Repository foundation**

The repository is being initialized. The first implementation milestone is a working simulation of 10 synthetic patients and their vital signs.

## Planned capabilities

- Monitor 10 simulated patients.
- Generate heart rate (HR), oxygen saturation (SpO₂), body temperature (TEMP), and respiratory rate (RR).
- Display live-style updates in a Streamlit dashboard.
- Apply configurable educational alert rules.
- Store readings and alert history locally.
- Visualize trends and export data to CSV.
- Measure update and alert-processing latency for the real-time systems study.

## Current implementation

- Synthetic simulation engine for 10 patients.
- Periodic Streamlit dashboard refresh.
- Educational warning and critical alert rules for all four vital-sign metrics.
- Current alert view and a bounded recent alert history (up to 100 events).
- Local SQLite persistence for patient readings and generated alerts.
- Per-patient historical charts for each vital-sign metric.
- CSV export of a selected patient's stored readings.
- Automated tests for simulation bounds and alert classification.

## Run and test locally

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

SQLite data is created automatically at `data/rt_pms.sqlite3` when the app starts. The database is local to the machine running the app and is excluded from Git.

Run automated tests with:

```bash
python -m pytest -q
```

## Technology

Python, Streamlit, Plotly, Pandas, and SQLite. The project is designed to run locally without paid services or external medical devices.

## Safety and scope

This project uses synthetic data only. It is an academic simulation, not a medical device, diagnostic tool, or substitute for professional medical care. Its timing model is intended for soft real-time study; hard real-time guarantees are not claimed.

## Run locally

Setup instructions will be added as the application is implemented.

## License

No license has been selected yet. All rights remain with the repository owner.