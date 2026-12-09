"""أدوات العرض المشتركة وهوية واجهة RT-PMS."""

import pandas as pd

METRIC_LABELS = {
    "heart_rate": "نبض القلب",
    "spo2": "تشبع الأكسجين",
    "temperature": "درجة الحرارة",
    "respiratory_rate": "معدل التنفس",
}


def translate_alerts(alerts: list[dict]) -> pd.DataFrame:
    """ترجمة حقول التنبيهات للعرض في الواجهة."""
    frame = pd.DataFrame(alerts)
    if frame.empty:
        return frame
    frame = frame.rename(columns={
        "timestamp": "وقت التنبيه", "patient_id": "رقم المريض",
        "patient_name": "اسم المريض", "metric": "المؤشر الحيوي",
        "value": "القراءة", "unit": "الوحدة",
        "severity": "مستوى الخطورة", "message": "تفاصيل التنبيه",
    })
    frame["مستوى الخطورة"] = frame["مستوى الخطورة"].replace(
        {"WARNING": "تحذير", "CRITICAL": "حرج"}
    )
    frame["المؤشر الحيوي"] = frame["المؤشر الحيوي"].replace({
        "Heart rate": "نبض القلب", "SpO₂": "تشبع الأكسجين",
        "Temperature": "درجة الحرارة", "Respiratory rate": "معدل التنفس",
    })
    replacements = {
        r"Heart rate is below the configured range": "نبض القلب أقل من المجال المحدد",
        r"Heart rate is above the configured range": "نبض القلب أعلى من المجال المحدد",
        r"SpO₂ is below the configured range": "تشبع الأكسجين أقل من المجال المحدد",
        r"SpO₂ is above the configured range": "تشبع الأكسجين أعلى من المجال المحدد",
        r"Temperature is below the configured range": "درجة الحرارة أقل من المجال المحدد",
        r"Temperature is above the configured range": "درجة الحرارة أعلى من المجال المحدد",
        r"Respiratory rate is below the configured range": "معدل التنفس أقل من المجال المحدد",
        r"Respiratory rate is above the configured range": "معدل التنفس أعلى من المجال المحدد",
    }
    frame["تفاصيل التنبيه"] = frame["تفاصيل التنبيه"].replace(replacements, regex=True)
    return frame


def apply_rtl() -> None:
    """تطبيق الهوية البصرية الاحترافية والتنسيق العربي RTL."""
    import streamlit as st

    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@400;500;600;700&display=swap');
        :root {
          --rt-bg: #07111f; --rt-panel: #101d2d; --rt-panel-2: #142338;
          --rt-line: rgba(148, 163, 184, .15); --rt-text: #e8f0fa;
          --rt-muted: #91a4ba; --rt-cyan: #36c5d8; --rt-blue: #5488ff;
          --rt-green: #28c997; --rt-amber: #f5b84b; --rt-red: #ff6577;
        }
        html, body, [class*="css"], button, input, textarea {
          font-family: 'IBM Plex Sans Arabic', 'Segoe UI', sans-serif !important;
        }
        [data-testid="stAppViewContainer"] {
          background:
            radial-gradient(ellipse at 12% 0%, rgba(39,112,166,.16), transparent 34%),
            radial-gradient(ellipse at 95% 12%, rgba(44,190,190,.08), transparent 28%),
            var(--rt-bg);
          color: var(--rt-text); direction: rtl;
        }
        [data-testid="stHeader"] { background: rgba(7,17,31,.72); }
        [data-testid="stMain"] { direction: rtl; }
        .block-container { max-width: 1500px; padding-top: 2rem; padding-bottom: 3rem; }
        [data-testid="stSidebar"] {
          background: linear-gradient(180deg,#0d1b2b 0%,#091522 100%);
          border-left: 1px solid var(--rt-line); border-right: 0;
        }
        [data-testid="stSidebar"] > div { direction: rtl; }
        [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] { text-align: right; }
        [data-testid="stSidebar"] [data-testid="stRadio"] label { 
          padding: .48rem .65rem; border-radius: 10px; transition: .2s ease;
        }
        [data-testid="stSidebar"] [data-testid="stSidebarNav"] { padding: 4px 10px 14px; }
        [data-testid="stSidebar"] [data-testid="stSidebarNav"] a {
          border:1px solid transparent; border-radius:11px; margin:3px 0;
          padding:9px 12px; color:#b8c9d9; transition:all .18s ease;
        }
        [data-testid="stSidebar"] [data-testid="stSidebarNav"] a:hover {
          background:rgba(54,197,216,.09); border-color:rgba(54,197,216,.16);
          color:#eaf8ff;
        }
        [data-testid="stSidebar"] [data-testid="stSidebarNav"] a[aria-current="page"] {
          background:linear-gradient(100deg,rgba(31,130,157,.22),rgba(40,100,150,.13));
          border-color:rgba(54,197,216,.25); color:#75e0e5; font-weight:700;
        }
        [data-testid="stSidebar"] [data-testid="stSidebarNav"] span {
          font-size:.91rem;
        }
        [data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
          background: rgba(54,197,216,.10);
        }
        h1,h2,h3,h4,p,label,span,div { text-align: inherit; }
        h1 { color:#f3f7fc !important; font-weight:700 !important; letter-spacing:-.5px; }
        h2,h3 { color:#e4edf8 !important; font-weight:650 !important; }
        [data-testid="stCaptionContainer"], .stCaption { color:var(--rt-muted) !important; }
        [data-testid="stMetric"] {
          background: linear-gradient(145deg,rgba(20,35,56,.96),rgba(13,27,43,.96));
          border:1px solid var(--rt-line); border-radius:16px;
          padding:18px 20px; box-shadow:0 10px 28px rgba(0,0,0,.13);
          direction:rtl; text-align:right; min-height:112px;
        }
        [data-testid="stMetricLabel"] { color:#9fb2c8 !important; font-size:.88rem; }
        [data-testid="stMetricValue"] { color:#f5f9ff !important; font-weight:700; }
        [data-testid="stMetricDelta"] { direction:rtl; }
        [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"] { }
        [data-testid="stDataFrame"] [role="grid"], [data-testid="stTable"] { direction:rtl; }
        [data-testid="stDataFrame"], [data-testid="stTable"] {
          border:1px solid var(--rt-line); border-radius:14px; overflow:hidden;
        }
        [data-testid="stPlotlyChart"] {
          background:rgba(15,29,46,.78); border:1px solid var(--rt-line);
          border-radius:16px; padding:10px 8px 2px;
        }
        [data-testid="stAlert"] { border-radius:13px; border:1px solid var(--rt-line); }
        .stButton > button, .stDownloadButton > button {
          border-radius:10px; border:1px solid rgba(54,197,216,.32);
          background:linear-gradient(135deg,#147c98,#2367a8);
          color:#fff; font-weight:600; padding:.55rem 1rem;
          transition:transform .18s ease, box-shadow .18s ease;
        }
        .stButton > button:hover, .stDownloadButton > button:hover {
          transform:translateY(-1px); box-shadow:0 8px 22px rgba(35,130,180,.22);
          border-color:var(--rt-cyan); color:#fff;
        }
        [data-testid="stTextInput"] input, [data-testid="stSelectbox"] div[data-baseweb="select"],
        [data-testid="stMultiSelect"] div[data-baseweb="select"] {
          border-radius:10px;
        }
        [data-baseweb="tab-list"] { gap:8px; }
        [data-baseweb="tab"] { border-radius:10px 10px 0 0; }
        hr { border-color:var(--rt-line) !important; }
        .rt-hero {
          position:relative; overflow:hidden; padding:26px 30px; margin:4px 0 22px;
          border:1px solid rgba(86,170,210,.24); border-radius:20px;
          background:linear-gradient(112deg,rgba(18,53,79,.96),rgba(14,32,52,.96) 58%,rgba(15,54,67,.92));
          box-shadow:0 18px 45px rgba(0,0,0,.18);
        }
        .rt-hero:after {
          content:''; position:absolute; width:260px; height:260px; left:-70px; top:-145px;
          border:1px solid rgba(75,210,220,.2); border-radius:50%;
          box-shadow:0 0 0 24px rgba(75,210,220,.035),0 0 0 52px rgba(75,210,220,.025);
        }
        .rt-kicker { color:#65d7df; font-size:.78rem; font-weight:700; letter-spacing:1.6px; }
        .rt-hero-title { color:#f4f9ff; font-size:1.8rem; font-weight:700; margin:7px 0 5px; }
        .rt-hero-sub { color:#b3c7d9; font-size:.95rem; }
        .rt-chip {
          display:inline-block; padding:6px 11px; margin:12px 0 0 7px;
          border-radius:30px; color:#b9f5e4; background:rgba(40,201,151,.12);
          border:1px solid rgba(40,201,151,.25); font-size:.78rem;
        }

        .rt-patient-card {
          transition:transform .18s ease,border-color .18s ease,box-shadow .18s ease;
          background:linear-gradient(145deg,rgba(18,34,54,.98),rgba(12,25,41,.98));
          border:1px solid rgba(148,163,184,.16); border-radius:17px;
          padding:17px 18px; margin:0 0 14px;
          box-shadow:0 10px 28px rgba(0,0,0,.12);
        }
        .rt-patient-card:hover {transform:translateY(-2px);border-color:rgba(54,197,216,.30);box-shadow:0 14px 32px rgba(0,0,0,.2);}
        .rt-patient-top {display:flex;justify-content:space-between;align-items:center;gap:12px;margin-bottom:14px;}
        .rt-patient-name {font-size:1rem;font-weight:700;color:#edf6ff;}
        .rt-patient-id {font-size:.76rem;color:#91a9bf;margin-top:3px;}
        .rt-status {font-size:.74rem;font-weight:700;padding:5px 10px;border-radius:20px;white-space:nowrap;}
        .rt-status-ok {color:#8ce8c8;background:rgba(40,201,151,.12);border:1px solid rgba(40,201,151,.24);}
        .rt-status-warn {color:#ffd27c;background:rgba(245,184,75,.12);border:1px solid rgba(245,184,75,.25);}
        .rt-status-critical {color:#ff9eaa;background:rgba(255,101,119,.12);border:1px solid rgba(255,101,119,.25);}
        .rt-vitals {display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;}
        .rt-vital {background:rgba(255,255,255,.035);border:1px solid rgba(148,163,184,.09);border-radius:11px;padding:10px 8px;min-width:0;}
        .rt-vital-label {font-size:.7rem;color:#91a4ba;margin-bottom:5px;}
        .rt-vital-value {font-size:1.05rem;font-weight:700;color:#eaf6ff;white-space:nowrap;}
        .rt-vital-unit {font-size:.65rem;color:#8da4bb;margin-right:3px;}
        .rt-panel-title {font-size:1.08rem;font-weight:700;color:#eaf3fc;margin:20px 0 12px;}
        @media(max-width:900px){.rt-vitals{grid-template-columns:repeat(2,minmax(0,1fr));}}
        .rt-section {
          display:flex; align-items:center; gap:10px; margin:20px 0 12px;
          color:#eaf3fc; font-size:1.08rem; font-weight:700;
        }
        .rt-section:before {
          content:''; width:4px; height:22px; border-radius:4px; background:var(--rt-cyan);
        }
        @media(max-width:768px) {
          [data-testid="stSidebar"] [data-testid="stSidebarNav"] a {padding:8px 9px;}
          .rt-status {font-size:.68rem;padding:4px 7px;}
          .rt-patient-card {padding:13px 12px;}
          .rt-vital-value {font-size:.96rem;}
          [data-testid="stDataFrame"] {font-size:.82rem;}
        }
        @media(max-width:768px) {
          .block-container { padding:1rem .8rem 2rem; }
          .rt-hero { padding:20px; }
          .rt-hero-title { font-size:1.35rem; }
          [data-testid="stMetric"] { padding:13px; min-height:95px; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def page_header(title: str, subtitle: str, kicker: str = "RT-PMS / CONTROL CENTER") -> None:
    """عرض رأس موحد لصفحات النظام."""
    import streamlit as st

    st.markdown(
        f"""
        <section class="rt-hero">
          <div class="rt-kicker">{kicker}</div>
          <div class="rt-hero-title">{title}</div>
          <div class="rt-hero-sub">{subtitle}</div>
        </section>
        """,
        unsafe_allow_html=True,
    )


def style_figure(figure) -> None:
    """توحيد ألوان وتنسيق الرسوم البيانية مع الهوية الداكنة."""
    figure.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Arial", color="#dce8f5", size=12),
        title=dict(font=dict(size=16, color="#f0f6ff"), x=0.98, xanchor="right"),
        margin=dict(l=18, r=18, t=55, b=24),
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    figure.update_xaxes(showgrid=True, gridcolor="rgba(148,163,184,.12)", zeroline=False)
    figure.update_yaxes(showgrid=True, gridcolor="rgba(148,163,184,.12)", zeroline=False)
    line_traces = [
        trace for trace in figure.data
        if getattr(trace, "mode", None) and "lines" in trace.mode
    ]
    for trace in figure.data:
        if getattr(trace, "mode", None) and "lines" in trace.mode:
            trace.line.width = 2.8
            # Keep Plotly's distinct palette for comparison charts.
            if len(line_traces) == 1:
                trace.line.color = "#36c5d8"
        if getattr(trace, "mode", None) and "markers" in trace.mode:
            trace.marker.size = 5
