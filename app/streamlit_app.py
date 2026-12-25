
import json
import tempfile
from io import BytesIO
from pathlib import Path

import pandas as pd
import altair as alt
import streamlit as st

from datacraft.core.loader import load_dataset
from datacraft.core.profiler import profile_dataset
from datacraft.core.validator import validate_dataset
from datacraft.core.cleaner import clean_dataset


# ==========================================
# PATHS
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = PROJECT_ROOT / "config" / "settings.json"


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="DataCraft | Data Processing",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ==========================================
# CUSTOM CSS
# ==========================================

st.markdown(
    """
    <style>
    :root {
        --void: #070510;
        --deep: #0D0820;
        --panel: rgba(25, 15, 48, 0.88);
        --panel-2: rgba(34, 19, 62, 0.82);
        --violet: #B66BFF;
        --purple: #8B5CF6;
        --magenta: #F05BFF;
        --lavender: #D9C4FF;
        --ice: #8DEBFF;
        --text: #F7F0FF;
        --muted: #B5A5D0;
        --line: rgba(190, 139, 255, 0.22);
        --violet-glow: rgba(164, 92, 255, 0.34);
        --pink-glow: rgba(240, 91, 255, 0.22);
    }

    html, body, [data-testid="stAppViewContainer"] {
        background: var(--void);
        color: var(--text);
    }

    .stApp {
        background:
            radial-gradient(ellipse at 78% 8%, rgba(139, 92, 246, .30), transparent 34%),
            radial-gradient(ellipse at 8% 35%, rgba(240, 91, 255, .17), transparent 32%),
            radial-gradient(ellipse at 82% 82%, rgba(87, 54, 180, .22), transparent 38%),
            linear-gradient(135deg, #070510 0%, #100821 48%, #090615 100%);
        color: var(--text);
        isolation: isolate;
    }

    /* Slow aurora haze + subtle cyber grid */
    .stApp::before {
        content: "";
        position: fixed;
        inset: -35%;
        z-index: -1;
        pointer-events: none;
        background: conic-gradient(from 0deg at 50% 50%,
            transparent 0deg, rgba(151, 76, 255, .10) 65deg,
            transparent 130deg, rgba(240, 91, 255, .09) 205deg,
            transparent 275deg, rgba(116, 89, 255, .10) 330deg, transparent 360deg);
        filter: blur(70px);
        animation: aurora-drift 28s linear infinite;
    }

    .stApp::after {
        content: "";
        position: fixed;
        inset: 0;
        z-index: -1;
        pointer-events: none;
        opacity: .16;
        background-image: linear-gradient(rgba(190,139,255,.075) 1px, transparent 1px),
                          linear-gradient(90deg, rgba(190,139,255,.075) 1px, transparent 1px);
        background-size: 54px 54px;
        mask-image: linear-gradient(to bottom, black, transparent 88%);
    }

    @keyframes aurora-drift {
        0% { transform: rotate(0deg) scale(1); }
        50% { transform: rotate(180deg) scale(1.08); }
        100% { transform: rotate(360deg) scale(1); }
    }

    @keyframes violet-pulse {
        0%, 100% { box-shadow: 0 0 16px rgba(182,107,255,.13), inset 0 0 16px rgba(182,107,255,.025); }
        50% { box-shadow: 0 0 28px rgba(182,107,255,.25), inset 0 0 20px rgba(182,107,255,.05); }
    }

    @keyframes gradient-flow {
        0% { background-position: 0% 50%; }
        100% { background-position: 200% 50%; }
    }

    .main .block-container {
        padding-top: 2.2rem;
        padding-bottom: 4rem;
        max-width: 1500px;
    }

    header[data-testid="stHeader"] {
        background: rgba(7, 5, 16, .58);
        backdrop-filter: blur(18px);
    }

    section[data-testid="stSidebar"] {
        background:
            radial-gradient(ellipse at 12% 0%, rgba(182,107,255,.20), transparent 42%),
            linear-gradient(180deg, #130B27 0%, #0C081B 56%, #10091F 100%);
        border-right: 1px solid rgba(182,107,255,.28);
        box-shadow: 10px 0 45px rgba(99, 42, 180, .12);
    }

    section[data-testid="stSidebar"] > div {
        background: transparent;
    }

    section[data-testid="stSidebar"] h1 {
        color: var(--lavender);
        font-weight: 900;
        letter-spacing: -1.4px;
        text-shadow: 0 0 9px rgba(217,196,255,.72), 0 0 28px rgba(182,107,255,.62);
    }

    section[data-testid="stSidebar"] hr, hr {
        border-color: var(--line);
        opacity: 1;
    }

    .main-title {
        font-size: clamp(2.3rem, 5vw, 4rem);
        line-height: 1.04;
        font-weight: 950;
        letter-spacing: -2px;
        background: linear-gradient(100deg, #FFFFFF 0%, #D9C4FF 26%, #B66BFF 57%, #F05BFF 82%, #8DEBFF 100%);
        background-size: 220% auto;
        -webkit-background-clip: text;
        background-clip: text;
        -webkit-text-fill-color: transparent;
        animation: gradient-flow 9s linear infinite;
        filter: drop-shadow(0 0 22px rgba(182,107,255,.24));
        margin-bottom: .1rem;
    }

    .subtitle { color: var(--muted); font-size: 1rem; margin-top: .55rem; }
    .section-title { color: var(--lavender); font-size: 1.45rem; font-weight: 850; margin-top: 28px; text-shadow: 0 0 18px rgba(182,107,255,.18); }
    h1, h2, h3, h4 { color: var(--text); letter-spacing: -.45px; }
    p, label, [data-testid="stMarkdownContainer"] { color: inherit; }

    div[data-testid="stMetric"] {
        position: relative;
        overflow: hidden;
        background: linear-gradient(145deg, rgba(39,22,72,.94), rgba(17,11,37,.96));
        border: 1px solid rgba(182,107,255,.30);
        border-radius: 18px;
        padding: 19px 20px;
        box-shadow: 0 12px 32px rgba(0,0,0,.24), inset 0 1px 0 rgba(255,255,255,.07);
        transition: transform .28s ease, border-color .28s ease, box-shadow .28s ease;
    }

    div[data-testid="stMetric"]::before {
        content: "";
        position: absolute;
        width: 130px; height: 130px;
        top: -82px; right: -55px;
        border-radius: 50%;
        background: rgba(182,107,255,.22);
        filter: blur(24px);
        transition: opacity .3s ease;
    }

    div[data-testid="stMetric"]:hover {
        transform: translateY(-5px) scale(1.012);
        border-color: rgba(240,91,255,.72);
        box-shadow: 0 16px 38px rgba(0,0,0,.30), 0 0 26px rgba(182,107,255,.22);
    }

    div[data-testid="stMetricLabel"] { color: #C2B0E2; font-size: .76rem; letter-spacing: .09em; text-transform: uppercase; }
    div[data-testid="stMetricValue"] { color: var(--lavender); font-weight: 900; text-shadow: 0 0 18px rgba(182,107,255,.38); }

    .stButton > button, div[data-testid="stDownloadButton"] > button {
        position: relative;
        overflow: hidden;
        color: #160A2B;
        background: linear-gradient(105deg, #D9C4FF 0%, #B66BFF 38%, #F05BFF 72%, #8DEBFF 100%);
        background-size: 220% 100%;
        border: 1px solid rgba(255,255,255,.22);
        border-radius: 11px;
        font-weight: 850;
        padding: .62rem 1.4rem;
        box-shadow: 0 7px 24px rgba(182,107,255,.24), 0 0 18px rgba(240,91,255,.10);
        transition: transform .22s ease, box-shadow .22s ease, background-position .5s ease;
    }

    .stButton > button:hover, div[data-testid="stDownloadButton"] > button:hover {
        color: #10051E;
        transform: translateY(-3px);
        background-position: 100% 50%;
        box-shadow: 0 10px 30px rgba(182,107,255,.38), 0 0 28px rgba(240,91,255,.22);
        border-color: rgba(255,255,255,.48);
    }

    .stButton > button:active, div[data-testid="stDownloadButton"] > button:active { transform: translateY(-1px) scale(.99); }
    .stButton > button:focus, div[data-testid="stDownloadButton"] > button:focus { outline: 2px solid var(--ice); outline-offset: 3px; }

    div[data-testid="stFileUploader"] {
        background: linear-gradient(135deg, rgba(31,18,58,.88), rgba(17,11,37,.88));
        border: 1px dashed rgba(182,107,255,.62);
        border-radius: 17px;
        padding: 15px;
        box-shadow: inset 0 0 25px rgba(182,107,255,.055);
        transition: border-color .25s ease, box-shadow .25s ease, transform .25s ease;
    }
    div[data-testid="stFileUploader"]:hover { border-color: var(--magenta); box-shadow: 0 0 26px rgba(182,107,255,.18); transform: translateY(-2px); }

    div[data-testid="stDataFrame"], div[data-testid="stTable"] {
        border: 1px solid rgba(182,107,255,.27);
        border-radius: 14px;
        overflow: hidden;
        box-shadow: 0 10px 30px rgba(0,0,0,.18);
    }

    .stTextInput input, .stNumberInput input, .stTextArea textarea,
    div[data-baseweb="select"] > div {
        background: rgba(24,14,47,.96);
        border: 1px solid rgba(182,107,255,.30);
        border-radius: 10px;
        color: var(--text);
    }
    .stTextInput input:focus, .stNumberInput input:focus, .stTextArea textarea:focus {
        border-color: var(--magenta);
        box-shadow: 0 0 0 1px var(--magenta), 0 0 17px rgba(182,107,255,.23);
    }

    .stRadio label, .stCheckbox label, .stSelectbox label, .stMultiSelect label,
    .stNumberInput label, .stTextInput label { color: #E9DFFF; }

    div[data-testid="stExpander"] {
        background: linear-gradient(120deg, rgba(27,16,52,.82), rgba(17,11,36,.82));
        border: 1px solid rgba(182,107,255,.25);
        border-radius: 13px;
        transition: border-color .2s ease, box-shadow .2s ease;
    }
    div[data-testid="stExpander"]:hover { border-color: rgba(240,91,255,.55); box-shadow: 0 0 20px rgba(182,107,255,.10); }

    div[data-testid="stAlert"] { border-radius: 13px; border: 1px solid rgba(182,107,255,.26); background: rgba(30,17,56,.82); }
    div[data-testid="stProgress"] > div > div > div { background: linear-gradient(90deg, var(--purple), var(--magenta), var(--ice)); }
    a { color: var(--ice) !important; }
    ::selection { background: rgba(182,107,255,.42); color: #FFFFFF; }

    ::-webkit-scrollbar { width: 10px; height: 10px; }
    ::-webkit-scrollbar-track { background: #0B0718; }
    ::-webkit-scrollbar-thumb { background: linear-gradient(180deg, #8B5CF6, #F05BFF); border-radius: 20px; border: 2px solid #0B0718; }
    ::-webkit-scrollbar-thumb:hover { background: linear-gradient(180deg, #B66BFF, #8DEBFF); }

    /* AURORA NOIR — analytics surfaces */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background: linear-gradient(145deg, rgba(27, 19, 48, .88), rgba(15, 11, 29, .92));
        border: 1px solid rgba(183, 143, 255, .19);
        border-radius: 20px;
        box-shadow: 0 14px 38px rgba(0, 0, 0, .20), inset 0 1px 0 rgba(255,255,255,.035);
    }
    div[data-testid="stVerticalBlockBorderWrapper"]:hover {
        border-color: rgba(183, 143, 255, .34);
    }
    div[data-testid="stVegaLiteChart"] {
        background: transparent;
        border-radius: 14px;
    }
    div[data-testid="stDataFrame"] [data-testid="glideDataEditor"] {
        background: rgba(17, 12, 31, .8);
    }
    .eyebrow {
        color: #BCA8DD;
        font-size: .72rem;
        font-weight: 800;
        letter-spacing: .14em;
        text-transform: uppercase;
        margin-bottom: .25rem;
    }
    .dashboard-heading {
        color: #F4EDFF;
        font-size: 1.55rem;
        font-weight: 850;
        letter-spacing: -.04em;
        margin: 0 0 .2rem 0;
    }
    .dashboard-subheading { color: #A99BBE; font-size: .92rem; margin: 0 0 1.2rem 0; }

    @media (prefers-reduced-motion: reduce) {
        *, *::before, *::after { animation-duration: .01ms !important; animation-iteration-count: 1 !important; transition-duration: .01ms !important; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ==========================================
# SESSION STATE
# ==========================================

DEFAULT_STATE = {
    "dataset": None,
    "loaded_file_name": None,
    "validation_report": None,
    "cleaned_dataset": None,
    "cleaning_report": None,
}

for key, default_value in DEFAULT_STATE.items():
    if key not in st.session_state:
        st.session_state[key] = default_value


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def format_bytes(size):
    """Convert bytes into a readable format."""

    size = float(size)

    for unit in ["B", "KB", "MB", "GB"]:
        if size < 1024:
            return f"{size:.2f} {unit}"

        size /= 1024

    return f"{size:.2f} TB"


def display_dataset_metrics(df):
    """Display basic dataset metrics."""

    col1, col2, col3 = st.columns(3)

    col1.metric("TOTAL ROWS", f"{len(df):,}")
    col2.metric("TOTAL COLUMNS", f"{len(df.columns):,}")
    col3.metric(
        "MISSING VALUES",
        f"{int(df.isna().sum().sum()):,}",
    )


def get_profile(df):
    """Generate a dataset profile."""

    return profile_dataset(df)


def display_profile_overview(profile):
    """Display general profiling information."""

    overview = profile["overview"]

    st.markdown("### Dataset Profile")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "DUPLICATE ROWS",
        f"{overview['duplicate_rows']:,}",
    )

    col2.metric(
        "MEMORY USAGE",
        format_bytes(overview["memory_usage_bytes"]),
    )

    col3.metric(
        "TOTAL COLUMNS",
        f"{overview['total_columns']:,}",
    )


def display_column_profile(profile):
    """Build a DataFrame containing column information."""

    rows = []

    for column, info in profile["columns"].items():

        rows.append({
            "Column": column,
            "Data Type": info["data_type"],
            "Missing Values": info["missing_count"],
            "Missing (%)": info["missing_percentage"],
            "Unique Values": info["unique_count"],
            "Sample Values": ", ".join(info["sample_values"]),
        })

    return pd.DataFrame(rows)


def chart_theme(chart, height=280):
    """Apply the shared AURORA NOIR styling to Altair charts."""
    return (
        chart.properties(height=height)
        .configure(background="transparent")
        .configure_view(strokeOpacity=0)
        .configure_axis(
            labelColor="#B9ACD0",
            titleColor="#DCCBFA",
            gridColor="rgba(190, 160, 230, 0.12)",
            domainColor="rgba(190, 160, 230, 0.20)",
            tickColor="rgba(190, 160, 230, 0.20)",
            labelFontSize=11,
            titleFontSize=12,
        )
        .configure_legend(labelColor="#D9CBEF", titleColor="#D9CBEF")
    )


def display_missing_values_chart(profile):
    """Display a styled, data-driven missing-value chart."""
    missing_df = pd.DataFrame([
        {
            "Column": str(column),
            "Missing values": int(info["missing_count"]),
            "Missing (%)": float(info["missing_percentage"]),
        }
        for column, info in profile["columns"].items()
    ])
    missing_df = missing_df[missing_df["Missing values"] > 0]

    if missing_df.empty:
        st.success("No missing values found in this dataset.")
        return

    missing_df = missing_df.sort_values("Missing values", ascending=True)
    chart = alt.Chart(missing_df).mark_bar(
        cornerRadiusEnd=7,
        color="#A879FF",
        height=18,
    ).encode(
        x=alt.X("Missing values:Q", title="Missing values",
                axis=alt.Axis(format="~s")),
        y=alt.Y("Column:N", sort="-x", title=None),
        tooltip=[
            alt.Tooltip("Column:N"),
            alt.Tooltip("Missing values:Q", format=","),
            alt.Tooltip("Missing (%):Q", format=".2f"),
        ],
    )
    st.altair_chart(chart_theme(chart, max(
        180, 34 * len(missing_df))), use_container_width=True)


def display_data_type_chart(df):
    """Show the current dataset's data-type composition."""
    counts = df.dtypes.astype(str).value_counts().rename_axis(
        "Data type").reset_index(name="Columns")
    if counts.empty:
        st.info("No columns available.")
        return

    chart = alt.Chart(counts).mark_arc(
        innerRadius=72,
        outerRadius=112,
        cornerRadius=5,
        padAngle=0.025,
    ).encode(
        theta=alt.Theta("Columns:Q", stack=True),
        color=alt.Color(
            "Data type:N",
            scale=alt.Scale(range=["#A879FF", "#6D5DFB",
                            "#E879F9", "#5EDBC8", "#8AB4FF", "#F0B66D"]),
            legend=alt.Legend(title=None, orient="bottom", labelLimit=180),
        ),
        tooltip=[alt.Tooltip("Data type:N"), alt.Tooltip("Columns:Q")],
    )
    st.altair_chart(chart_theme(chart, 290), use_container_width=True)


def display_numeric_analysis(df, profile, key_prefix):
    """Display an interactive histogram and statistics for a numeric column."""
    numeric_columns = [
        column for column, info in profile["columns"].items()
        if "statistics" in info and pd.api.types.is_numeric_dtype(df[column])
    ]

    if not numeric_columns:
        st.info("No numeric columns found in this dataset.")
        return

    selected_column = st.selectbox(
        "Explore numeric column",
        numeric_columns,
        key=f"{key_prefix}_numeric_column",
    )
    values = pd.to_numeric(df[selected_column], errors="coerce").dropna()
    if values.empty:
        st.info("No numeric values available for this column.")
        return

    stats = profile["columns"][selected_column]["statistics"]
    metric_cols = st.columns(4)
    for col, label, key in zip(
        metric_cols,
        ["MINIMUM", "MAXIMUM", "MEAN", "MEDIAN"],
        ["minimum", "maximum", "mean", "median"],
    ):
        value = stats.get(key)
        col.metric(label, f"{value:,.2f}" if value is not None else "N/A")

    histogram = alt.Chart(pd.DataFrame({"Value": values})).mark_bar(
        color="#9B72F2",
        opacity=0.88,
        cornerRadiusTopLeft=4,
        cornerRadiusTopRight=4,
    ).encode(
        x=alt.X("Value:Q", bin=alt.Bin(maxbins=26), title=selected_column),
        y=alt.Y("count():Q", title="Frequency"),
        tooltip=[alt.Tooltip("count():Q", title="Rows")],
    )
    st.altair_chart(chart_theme(histogram, 300), use_container_width=True)


def display_categorical_analysis(df, key_prefix):
    """Show the most frequent values for a categorical column."""
    categorical_columns = [
        column for column in df.columns
        if not pd.api.types.is_numeric_dtype(df[column])
        and not pd.api.types.is_datetime64_any_dtype(df[column])
        and df[column].nunique(dropna=True) <= max(50, min(500, len(df) // 2 or 50))
    ]
    if not categorical_columns:
        st.info("No suitable categorical columns found.")
        return

    selected = st.selectbox(
        "Explore categorical column",
        categorical_columns,
        key=f"{key_prefix}_categorical_column",
    )
    counts = (
        df[selected].fillna("Missing").astype(str)
        .value_counts().head(10).rename_axis("Value").reset_index(name="Rows")
    )
    chart = alt.Chart(counts).mark_bar(
        color="#D477F2",
        cornerRadiusEnd=7,
    ).encode(
        x=alt.X("Rows:Q", title="Rows"),
        y=alt.Y("Value:N", sort="-x", title=None),
        tooltip=[alt.Tooltip("Value:N"), alt.Tooltip("Rows:Q", format=",")],
    )
    st.altair_chart(chart_theme(chart, max(
        200, 34 * len(counts))), use_container_width=True)


def load_settings():
    """Load project settings."""

    with open(CONFIG_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


def load_validation_config():
    """Load validation rules."""

    settings = load_settings()
    return settings.get("validation", {})


def build_validation_issue_table(report):
    """Convert validation issues into a DataFrame."""

    rows = []

    for issue in report["issues"]:

        rows.append({
            "Column": issue["column"],
            "Rule": issue["rule"],
            "Invalid Count": issue["invalid_count"],
            "Message": issue["message"],
        })

    return pd.DataFrame(rows)


def reset_processing_results():
    """Clear results associated with the previous dataset."""

    st.session_state.validation_report = None
    st.session_state.cleaned_dataset = None
    st.session_state.cleaning_report = None


def create_excel_file(df):
    """Create an Excel file in memory."""

    buffer = BytesIO()

    with pd.ExcelWriter(
        buffer,
        engine="openpyxl",
    ) as writer:

        df.to_excel(
            writer,
            index=False,
            sheet_name="Cleaned Data",
        )

    return buffer.getvalue()


# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.markdown(
        """
        <h1 style="
            color:#7CFF6B;
            font-size:32px;
            letter-spacing:-1px;
        ">
            DataCraft
        </h1>
        """,
        unsafe_allow_html=True,
    )

    st.caption("DATA PROCESSING TOOLKIT")

    st.divider()

    page = st.radio(
        "NAVIGATION",
        [
            "Dashboard",
            "Dataset Explorer",
            "Data Validation",
            "Data Cleaning",
            "Reports",
        ],
    )

    st.divider()

    st.markdown(
        """
        <div style="
            color:#64748B;
            font-size:13px;
            line-height:2;
        ">
            <b style="color:#7CFF6B;">VERSION 1.0.0</b><br>
            Developed by Mahdiyar<br>
            DataCraft Project
        </div>
        """,
        unsafe_allow_html=True,
    )


# ==========================================
# HEADER
# ==========================================

st.markdown(
    '<p class="main-title">DataCraft</p>',
    unsafe_allow_html=True,
)

st.markdown(
    '<p class="subtitle">'
    'Your intelligent data processing workspace.'
    '</p>',
    unsafe_allow_html=True,
)

st.divider()


# ==========================================
# DASHBOARD
# ==========================================

if page == "Dashboard":

    df = st.session_state.dataset

    st.markdown('<div class="eyebrow">WORKSPACE / OVERVIEW</div>',
                unsafe_allow_html=True)
    st.markdown('<div class="dashboard-heading">Analytics overview</div>',
                unsafe_allow_html=True)
    st.markdown(
        '<div class="dashboard-subheading">A live snapshot of your dataset, structure and data quality.</div>',
        unsafe_allow_html=True,
    )

    if df is not None:
        profile = get_profile(df)
        overview = profile["overview"]
        missing_values = int(df.isna().sum().sum())
        duplicate_rows = int(overview["duplicate_rows"])
        completeness = 100.0 if df.size == 0 else (
            1 - missing_values / df.size) * 100

        metric_cols = st.columns(4)
        metric_cols[0].metric("TOTAL RECORDS", f"{len(df):,}")
        metric_cols[1].metric("TOTAL FIELDS", f"{len(df.columns):,}")
        metric_cols[2].metric("MISSING CELLS", f"{missing_values:,}")
        metric_cols[3].metric("DATA COMPLETENESS", f"{completeness:.1f}%")

        st.markdown(" ")
        with st.container(border=True):
            left, right = st.columns([3, 1])
            with left:
                st.markdown(
                    f"**{st.session_state.loaded_file_name or 'Current dataset'}**")
                st.caption(
                    f"{len(df):,} rows  ·  {len(df.columns):,} columns  ·  {format_bytes(overview['memory_usage_bytes'])}")
            with right:
                st.markdown(
                    "<div style='text-align:right;color:#69DCC6;font-weight:800;padding-top:8px'>● DATASET LOADED</div>", unsafe_allow_html=True)

        chart_left, chart_right = st.columns([1.35, 1])
        with chart_left:
            with st.container(border=True):
                st.markdown("**Data quality · Missing values**")
                st.caption("Columns with missing cells in the active dataset")
                display_missing_values_chart(profile)
        with chart_right:
            with st.container(border=True):
                st.markdown("**Dataset structure · Data types**")
                st.caption("How your columns are distributed by type")
                display_data_type_chart(df)

        analysis_left, analysis_right = st.columns([1.2, 1])
        with analysis_left:
            with st.container(border=True):
                st.markdown("**Numeric distribution**")
                st.caption("Explore the shape and spread of numeric values")
                display_numeric_analysis(df, profile, "dashboard")
        with analysis_right:
            with st.container(border=True):
                st.markdown("**Category insights**")
                st.caption("Most frequent values in a categorical field")
                display_categorical_analysis(df, "dashboard")

        with st.container(border=True):
            st.markdown("**Dataset preview**")
            st.caption("First 10 records from the active dataset")
            st.dataframe(df.head(10), use_container_width=True,
                         hide_index=True)

        with st.container(border=True):
            st.markdown("**Column intelligence**")
            st.caption("A compact profile of every field")
            st.dataframe(display_column_profile(profile),
                         use_container_width=True, hide_index=True)

        st.caption(
            f"{duplicate_rows:,} duplicate rows detected  ·  {format_bytes(overview['memory_usage_bytes'])} memory footprint")

    else:
        metric_cols = st.columns(4)
        metric_cols[0].metric("TOTAL RECORDS", "0")
        metric_cols[1].metric("TOTAL FIELDS", "0")
        metric_cols[2].metric("MISSING CELLS", "0")
        metric_cols[3].metric("DATA COMPLETENESS", "—")
        with st.container(border=True):
            st.markdown("### Your analytics workspace is ready")
            st.write("Upload a CSV or Excel dataset in **Dataset Explorer** to generate live charts, data-quality insights and column statistics here.")
            st.info(
                "No sample or fabricated metrics are displayed. Every visualization will be calculated from your uploaded data.")

        st.markdown("#### Workflow")
        step_cols = st.columns(4)
        for col, number, title, description in zip(
            step_cols,
            ["01", "02", "03", "04"],
            ["Explore", "Validate", "Clean", "Export"],
            ["Inspect columns and distributions", "Configure quality rules",
                "Fix missing and duplicate data", "Download clean data and reports"],
        ):
            with col:
                with st.container(border=True):
                    st.markdown(
                        f"<div class='eyebrow'>{number}</div><b>{title}</b><p style='color:#A99BBE;font-size:.82rem'>{description}</p>", unsafe_allow_html=True)


# ==========================================
# DATASET EXPLORER
# ==========================================

elif page == "Dataset Explorer":

    st.header("Dataset Explorer")

    st.caption(
        "Upload and explore your CSV or Excel datasets."
    )

    uploaded_file = st.file_uploader(
        "Choose your dataset",
        type=["csv", "xlsx"],
        accept_multiple_files=False,
    )

    if uploaded_file is not None:

        st.write(
            f"Selected file: **{uploaded_file.name}**"
        )

        if st.button("Load Dataset", type="primary"):

            temp_path = None

            try:

                file_suffix = Path(
                    uploaded_file.name
                ).suffix.lower()

                with tempfile.NamedTemporaryFile(
                    mode="wb",
                    suffix=file_suffix,
                    delete=False,
                ) as temp_file:

                    temp_file.write(
                        uploaded_file.getbuffer()
                    )

                    temp_path = Path(temp_file.name)

                with st.spinner("Loading dataset..."):

                    df = load_dataset(temp_path)

                if df.empty:

                    st.warning(
                        "The uploaded dataset is empty."
                    )

                else:

                    st.session_state.dataset = df

                    st.session_state.loaded_file_name = (
                        uploaded_file.name
                    )

                    reset_processing_results()

                    st.success(
                        "Dataset loaded successfully!"
                    )

                    st.rerun()

            except Exception as exc:

                st.error(
                    f"Could not load dataset: {exc}"
                )

            finally:

                if (
                    temp_path is not None
                    and temp_path.exists()
                ):
                    temp_path.unlink()

    df = st.session_state.dataset

    if df is not None:

        profile = get_profile(df)

        st.divider()

        st.subheader("Dataset Information")

        st.caption(
            f"FILE: {st.session_state.loaded_file_name}"
        )

        display_dataset_metrics(df)

        st.divider()

        display_profile_overview(profile)

        st.divider()

        st.subheader("Data Preview")

        st.dataframe(
            df.head(20),
            use_container_width=True,
        )

        st.divider()

        st.subheader("Column Profiling")

        st.dataframe(
            display_column_profile(profile),
            use_container_width=True,
            hide_index=True,
        )

        st.divider()

        st.subheader("Missing Values Analysis")

        display_missing_values_chart(profile)

        st.divider()

        st.subheader("Numeric Column Analysis")

        display_numeric_analysis(
            df,
            profile,
            "explorer",
        )

        st.divider()

        st.subheader("Detailed Column Information")

        selected_column = st.selectbox(
            "Choose a column",
            list(profile["columns"].keys()),
            key="explorer_column_details",
        )

        column_info = profile["columns"][selected_column]

        st.markdown(f"#### {selected_column}")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "DATA TYPE",
            column_info["data_type"],
        )

        col2.metric(
            "UNIQUE VALUES",
            f"{column_info['unique_count']:,}",
        )

        col3.metric(
            "MISSING VALUES",
            f"{column_info['missing_percentage']}%",
        )

        st.markdown("**Sample Values**")

        if column_info["sample_values"]:
            st.write(column_info["sample_values"])
        else:
            st.info("No non-missing sample values.")

        if "statistics" in column_info:

            st.markdown("**Numeric Statistics**")

            st.json(column_info["statistics"])

    else:

        st.info(
            "No dataset loaded yet. Upload a file to begin."
        )


# ==========================================
# DATA VALIDATION
# ==========================================

elif page == "Data Validation":

    st.header("Data Validation")

    st.caption(
        "Validate your dataset using configurable data quality rules."
    )

    df = st.session_state.dataset

    if df is None:

        st.warning(
            "Please upload a dataset from Dataset Explorer first."
        )

    else:

        st.success(
            f"Active dataset: {st.session_state.loaded_file_name}"
        )

        st.divider()

        # Load settings only as optional defaults. Rules for unrelated
        # datasets are deliberately ignored.
        try:
            saved_validation = load_validation_config()
            if not isinstance(saved_validation, dict):
                saved_validation = {}
        except (OSError, json.JSONDecodeError) as exc:
            saved_validation = {}
            st.warning(
                f"Could not load saved validation defaults: {exc}. "
                "You can still configure rules below."
            )

        saved_required = saved_validation.get("required_columns", [])
        saved_column_rules = saved_validation.get("columns", {})

        if not isinstance(saved_required, list):
            saved_required = []
        if not isinstance(saved_column_rules, dict):
            saved_column_rules = {}

        available_columns = list(df.columns)
        available_column_names = [str(column) for column in available_columns]

        # Only apply saved required-column defaults if they exist in this
        # dataset. This prevents customer rules being applied to housing data.
        default_required = [
            column for column in saved_required
            if column in available_columns
        ]

        st.subheader("Validation Rules")
        st.write(
            "Configure checks for the currently loaded dataset. "
            "Saved rules are used only when their columns exist in this dataset."
        )

        col1, col2, col3 = st.columns(3)
        col1.metric("AVAILABLE COLUMNS", len(available_columns))
        col2.metric("SAVED RULE SETS MATCHING DATA", sum(
            1 for column in saved_column_rules if column in available_columns
        ))
        col3.metric("DATASET ROWS", f"{len(df):,}")

        required_columns = st.multiselect(
            "Required columns",
            options=available_columns,
            default=default_required,
            help="Selected columns must exist in the dataset."
        )

        additional_required = st.text_input(
            "Additional required column names (comma-separated)",
            placeholder="e.g. property_id, sale_price",
            help=(
                "Use this field to check for required columns that are "
                "currently missing from the uploaded dataset."
            ),
            key="validation_additional_required_columns",
        )

        required_columns = list(dict.fromkeys(
            required_columns
            + [name.strip()
               for name in additional_required.split(",") if name.strip()]
        ))

        st.divider()
        st.markdown("#### Column-level checks")
        st.caption(
            "Enable only the checks that make sense for each column. "
            "No assumptions are imposed on columns that have no rules selected."
        )

        column_rules = {}

        for column_index, column in enumerate(available_columns):

            saved_rules = saved_column_rules.get(column, {})
            if not isinstance(saved_rules, dict):
                saved_rules = {}

            with st.expander(f"{column}  ·  {df[column].dtype}"):

                not_null = st.checkbox(
                    "Values must not be missing (not_null)",
                    value=bool(saved_rules.get("not_null", False)),
                    key=f"validation_{column_index}_not_null",
                )

                unique = st.checkbox(
                    "Values must be unique (unique)",
                    value=bool(saved_rules.get("unique", False)),
                    key=f"validation_{column_index}_unique",
                )

                type_options = ["none", "string", "numeric", "integer"]
                saved_type = saved_rules.get("type", "none")
                if saved_type not in type_options:
                    saved_type = "none"

                expected_type = st.selectbox(
                    "Expected data type",
                    options=type_options,
                    index=type_options.index(saved_type),
                    format_func=lambda value: {
                        "none": "No type check",
                        "string": "String / Text",
                        "numeric": "Numeric",
                        "integer": "Integer",
                    }[value],
                    key=f"validation_{column_index}_type",
                )

                column_config = {}
                if not_null:
                    column_config["not_null"] = True
                if unique:
                    column_config["unique"] = True
                if expected_type != "none":
                    column_config["type"] = expected_type

                if expected_type in {"numeric", "integer"}:
                    min_enabled = st.checkbox(
                        "Set minimum value",
                        value="min" in saved_rules,
                        key=f"validation_{column_index}_min_enabled",
                    )
                    if min_enabled:
                        min_default = saved_rules.get("min", 0)
                        try:
                            min_default = float(min_default)
                        except (TypeError, ValueError):
                            min_default = 0.0
                        column_config["min"] = st.number_input(
                            "Minimum",
                            value=min_default,
                            step=1.0 if expected_type == "integer" else 0.1,
                            key=f"validation_{column_index}_min",
                        )

                    max_enabled = st.checkbox(
                        "Set maximum value",
                        value="max" in saved_rules,
                        key=f"validation_{column_index}_max_enabled",
                    )
                    if max_enabled:
                        max_default = saved_rules.get("max", 100)
                        try:
                            max_default = float(max_default)
                        except (TypeError, ValueError):
                            max_default = 100.0
                        column_config["max"] = st.number_input(
                            "Maximum",
                            value=max_default,
                            step=1.0 if expected_type == "integer" else 0.1,
                            key=f"validation_{column_index}_max",
                        )

                format_options = ["none", "email"]
                saved_format = saved_rules.get("format", "none")
                if saved_format not in format_options:
                    saved_format = "none"

                selected_format = st.selectbox(
                    "Format validation",
                    options=format_options,
                    index=format_options.index(saved_format),
                    format_func=lambda value: {
                        "none": "No format check",
                        "email": "Email address",
                    }[value],
                    key=f"validation_{column_index}_format",
                )
                if selected_format != "none":
                    column_config["format"] = selected_format

                allowed_values_enabled = st.checkbox(
                    "Restrict values to an allowed list",
                    value="allowed_values" in saved_rules,
                    key=f"validation_{column_index}_allowed_enabled",
                )
                if allowed_values_enabled:
                    saved_allowed = saved_rules.get("allowed_values", [])
                    if not isinstance(saved_allowed, list):
                        saved_allowed = []
                    allowed_text = st.text_input(
                        "Allowed values (comma-separated)",
                        value=", ".join(map(str, saved_allowed)),
                        key=f"validation_{column_index}_allowed_values",
                    )
                    allowed_items = [
                        item.strip() for item in allowed_text.split(",") if item.strip()]
                    if expected_type in {"numeric", "integer"}:
                        converted_items = []
                        for item in allowed_items:
                            try:
                                number = float(item)
                                converted_items.append(
                                    int(number) if expected_type == "integer" and number.is_integer(
                                    ) else number
                                )
                            except ValueError:
                                st.warning(
                                    f"'{item}' is not a valid numeric allowed value for {column}."
                                )
                        column_config["allowed_values"] = converted_items
                    else:
                        column_config["allowed_values"] = allowed_items

                if column_config:
                    column_rules[column] = column_config

        validation_rules = {
            "required_columns": required_columns,
            "columns": column_rules,
        }

        with st.expander("Review active validation configuration"):
            st.json(validation_rules)

        st.divider()
        st.subheader("Dataset Preview")
        st.dataframe(
            df.head(10),
            use_container_width=True,
        )

        st.divider()
        st.subheader("Run Validation")
        st.write(
            "Execute the configured validation rules against the active dataset."
        )

        if st.button(
            "Run Validation",
            type="primary",
            use_container_width=True,
        ):
            with st.spinner("Validating dataset..."):
                try:
                    report = validate_dataset(df, validation_rules)
                    st.session_state.validation_report = report
                    st.session_state.validation_rules_used = validation_rules
                except Exception as exc:
                    st.session_state.validation_report = None
                    st.error(f"Validation failed: {exc}")

        report = st.session_state.validation_report

        if report is not None:

            st.divider()
            st.subheader("Validation Results")

            total_issues = report["total_issues"]
            is_valid = report["is_valid"]
            affected_columns = len({
                issue["column"] for issue in report["issues"]
            })
            invalid_rows = len({
                index
                for issue in report["issues"]
                for index in issue["row_indices"]
            })

            col1, col2, col3, col4 = st.columns(4)
            col1.metric("VALIDATION STATUS",
                        "PASSED" if is_valid else "FAILED")
            col2.metric("TOTAL ISSUES", total_issues)
            col3.metric("AFFECTED COLUMNS", affected_columns)
            col4.metric("INVALID ROWS", invalid_rows)

            if is_valid:
                st.success("All configured validation rules passed!")
            else:
                st.error(f"Validation failed. {total_issues} issue(s) found.")

            st.divider()
            st.subheader("Issue Summary")

            if report["issues"]:
                issue_df = build_validation_issue_table(report)
                st.dataframe(
                    issue_df,
                    use_container_width=True,
                    hide_index=True,
                )

                st.divider()
                st.subheader("Detailed Issues")

                for index, issue in enumerate(report["issues"], start=1):
                    title = f"{index}. {issue['column']} — {issue['rule']}"
                    with st.expander(title, expanded=(index == 1)):
                        st.markdown(f"**Description:** {issue['message']}")
                        st.metric("INVALID VALUES", issue["invalid_count"])

                        if issue["row_indices"]:
                            st.markdown("**Affected Rows**")
                            st.write(issue["row_indices"])
                            invalid_data = df.loc[
                                df.index.isin(issue["row_indices"])
                            ]
                            st.dataframe(
                                invalid_data,
                                use_container_width=True,
                            )
                        else:
                            st.info(
                                "This issue does not refer to specific rows. "
                                "Check the dataset structure."
                            )
            else:
                st.success("No validation issues found.")

            st.divider()
            st.subheader("Export Validation Report")

            export_report = {
                **report,
                "dataset": st.session_state.loaded_file_name,
                "validation_rules": st.session_state.get(
                    "validation_rules_used", validation_rules
                ),
            }
            report_json = json.dumps(
                export_report,
                indent=4,
                ensure_ascii=False,
                default=str,
            )

            st.download_button(
                label="Download Validation Report (JSON)",
                data=report_json,
                file_name="datacraft_validation_report.json",
                mime="application/json",
                use_container_width=True,
            )

# ==========================================
# DATA CLEANING
# ==========================================

elif page == "Data Cleaning":

    st.header("Data Cleaning")

    st.caption(
        "Clean, transform and prepare your dataset "
        "without modifying the original data."
    )

    df = st.session_state.dataset

    if df is None:

        st.warning(
            "Please upload a dataset from Dataset Explorer first."
        )

    else:

        st.success(
            f"Active dataset: {st.session_state.loaded_file_name}"
        )

        st.divider()

        try:

            settings = load_settings()

            cleaning_config = settings.get(
                "cleaning",
                {},
            )

        except (OSError, json.JSONDecodeError) as exc:

            st.error(
                f"Could not load cleaning settings: {exc}"
            )

            st.stop()

        # ORIGINAL DATASET OVERVIEW

        st.subheader("Original Dataset")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "TOTAL ROWS",
            f"{len(df):,}",
        )

        col2.metric(
            "TOTAL COLUMNS",
            f"{len(df.columns):,}",
        )

        col3.metric(
            "MISSING VALUES",
            f"{int(df.isna().sum().sum()):,}",
        )

        col4.metric(
            "DUPLICATE ROWS",
            f"{int(df.duplicated().sum()):,}",
        )

        st.divider()

        # CLEANING CONFIGURATION

        st.subheader("Cleaning Configuration")

        st.write(
            "Choose the cleaning operations you want to apply."
        )

        col1, col2 = st.columns(2)

        with col1:

            trim_strings = st.checkbox(
                "Trim Whitespace",
                value=cleaning_config.get(
                    "trim_strings",
                    True,
                ),
                help="Remove unnecessary spaces from text values.",
            )

        with col2:

            remove_duplicate_rows = st.checkbox(
                "Remove Duplicate Rows",
                value=cleaning_config.get(
                    "remove_duplicate_rows",
                    True,
                ),
                help="Keep the first occurrence of each duplicate row.",
            )

        st.divider()

        # MISSING VALUE CONFIGURATION

        st.subheader("Missing Values Management")

        missing_strategy = st.selectbox(
            "Select a missing values strategy",
            options=["report", "drop", "fill"],
            index=["report", "drop", "fill"].index(
                cleaning_config.get("missing_strategy", "drop")
                if cleaning_config.get("missing_strategy", "drop")
                in ["report", "drop", "fill"]
                else "drop"
            ),
            format_func=lambda value: {
                "report": "Report Only",
                "drop": "Drop Missing Rows",
                "fill": "Fill Missing Values",
            }[value],
        )

        fill_method = "constant"
        fill_value = None
        can_run_cleaning = True

        if missing_strategy == "fill":

            fill_method = st.selectbox(
                "Select filling method",
                options=[
                    "constant",
                    "mean",
                    "median",
                    "mode",
                ],
                format_func=lambda value: {
                    "constant": "Constant Value",
                    "mean": "Mean",
                    "median": "Median",
                    "mode": "Mode",
                }[value],
            )

            if fill_method == "constant":

                numeric_missing = any(
                    pd.api.types.is_numeric_dtype(df[column])
                    and df[column].isna().any()
                    for column in df.columns
                )

                fill_value_input = st.text_input(
                    "Enter replacement value",
                    value="0",
                    help=(
                        "Enter a numeric value if your dataset "
                        "contains missing numeric values."
                    ),
                )

                if numeric_missing:

                    try:

                        fill_value = float(fill_value_input)

                    except ValueError:

                        can_run_cleaning = False

                        st.error(
                            "A numeric replacement value is required "
                            "for datasets with missing numeric values."
                        )

                else:

                    fill_value = fill_value_input

            elif fill_method in ["mean", "median"]:

                non_numeric_missing = [
                    column
                    for column in df.columns
                    if (
                        df[column].isna().any()
                        and not pd.api.types.is_numeric_dtype(
                            df[column]
                        )
                    )
                ]

                if non_numeric_missing:

                    can_run_cleaning = False

                    st.warning(
                        "Mean and Median can only process numeric "
                        "columns. These columns also contain missing "
                        "values: "
                        + ", ".join(map(str, non_numeric_missing))
                        + ". Use Mode or another strategy instead."
                    )

        st.divider()

        # RUN CLEANING

        st.subheader("Execute Cleaning")

        st.write(
            "The original dataset remains unchanged. "
            "The cleaned dataset will be stored separately."
        )

        if st.button(
            "Run Data Cleaning",
            type="primary",
            use_container_width=True,
            disabled=not can_run_cleaning,
        ):

            try:

                with st.spinner("Cleaning your dataset..."):

                    cleaned_df, cleaning_report = clean_dataset(
                        df=df,
                        trim_strings=trim_strings,
                        remove_duplicate_rows=remove_duplicate_rows,
                        missing_strategy=missing_strategy,
                        fill_value=fill_value,
                        fill_method=fill_method,
                    )

                st.session_state.cleaned_dataset = cleaned_df

                st.session_state.cleaning_report = cleaning_report

                st.success(
                    "Dataset cleaning completed successfully!"
                )

            except Exception as exc:

                st.session_state.cleaned_dataset = None
                st.session_state.cleaning_report = None

                st.error(
                    f"Cleaning failed: {exc}"
                )

        # CLEANING RESULTS

        cleaned_df = st.session_state.cleaned_dataset

        cleaning_report = st.session_state.cleaning_report

        if cleaned_df is not None and cleaning_report is not None:

            st.divider()

            st.subheader("Cleaning Results")

            rows_before = cleaning_report["rows_before"]
            rows_after = cleaning_report["rows_after"]

            missing_before = cleaning_report["missing_before"]
            missing_after = cleaning_report["missing_after"]

            removed_rows = rows_before - rows_after

            col1, col2, col3, col4 = st.columns(4)

            col1.metric(
                "ROWS BEFORE",
                f"{rows_before:,}",
            )

            col2.metric(
                "ROWS AFTER",
                f"{rows_after:,}",
                delta=f"{-removed_rows:,}" if removed_rows else "0",
            )

            col3.metric(
                "MISSING BEFORE",
                f"{missing_before:,}",
            )

            col4.metric(
                "MISSING AFTER",
                f"{missing_after:,}",
                delta=f"{missing_after - missing_before:,}",
            )

            st.divider()

            # OPERATIONS REPORT

            st.subheader("Cleaning Operations Report")

            for index, step in enumerate(
                cleaning_report["steps"],
                start=1,
            ):

                operation = step["operation"]

                title = operation.replace(
                    "_",
                    " ",
                ).title()

                with st.expander(
                    f"{index}. {title}",
                    expanded=True,
                ):

                    if operation == "trim_whitespace":

                        col1, col2 = st.columns(2)

                        col1.metric(
                            "MODIFIED VALUES",
                            step["modified_values"],
                        )

                        col2.metric(
                            "PROCESSED COLUMNS",
                            step["columns_processed"],
                        )

                    elif operation == "remove_duplicates":

                        col1, col2 = st.columns(2)

                        col1.metric(
                            "REMOVED ROWS",
                            step["removed_rows"],
                        )

                        col2.metric(
                            "ROWS AFTER OPERATION",
                            step["rows_after"],
                        )

                    elif operation == "handle_missing_values":

                        col1, col2 = st.columns(2)

                        col1.metric(
                            "MISSING BEFORE",
                            step["missing_before"],
                        )

                        col2.metric(
                            "MISSING AFTER",
                            step["missing_after"],
                        )

                        st.write(
                            f"Strategy: **{step['strategy']}**"
                        )

            st.divider()

            # BEFORE AND AFTER COMPARISON

            st.subheader("Before & After Comparison")

            original_tab, cleaned_tab = st.tabs(
                [
                    "Original Dataset",
                    "Cleaned Dataset",
                ]
            )

            with original_tab:

                st.dataframe(
                    df.head(20),
                    use_container_width=True,
                )

            with cleaned_tab:

                st.dataframe(
                    cleaned_df.head(20),
                    use_container_width=True,
                )

            st.divider()

            # CLEANED DATASET OVERVIEW

            st.subheader("Cleaned Dataset Overview")

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "TOTAL ROWS",
                f"{len(cleaned_df):,}",
            )

            col2.metric(
                "TOTAL COLUMNS",
                f"{len(cleaned_df.columns):,}",
            )

            col3.metric(
                "MISSING VALUES",
                f"{int(cleaned_df.isna().sum().sum()):,}",
            )

            st.divider()

            # EXPORT CLEANED DATASET

            st.subheader("Export Cleaned Dataset")

            csv_data = cleaned_df.to_csv(
                index=False,
            ).encode("utf-8-sig")

            excel_data = create_excel_file(cleaned_df)

            col1, col2 = st.columns(2)

            with col1:

                st.download_button(
                    label="Download CSV",
                    data=csv_data,
                    file_name="datacraft_cleaned.csv",
                    mime="text/csv",
                    use_container_width=True,
                )

            with col2:

                st.download_button(
                    label="Download Excel",
                    data=excel_data,
                    file_name="datacraft_cleaned.xlsx",
                    mime=(
                        "application/vnd.openxmlformats-officedocument."
                        "spreadsheetml.sheet"
                    ),
                    use_container_width=True,
                )

            st.divider()

            # CLEANING REPORT DOWNLOAD

            st.subheader("Export Cleaning Report")

            report_json = json.dumps(
                cleaning_report,
                indent=4,
                ensure_ascii=False,
                default=str,
            )

            st.download_button(
                label="Download Cleaning Report (JSON)",
                data=report_json,
                file_name="datacraft_cleaning_report.json",
                mime="application/json",
                use_container_width=True,
            )

        else:

            st.info(
                "Configure your cleaning options and click "
                "'Run Data Cleaning' to see the results."
            )


# ==========================================
# REPORTS
# ==========================================

elif page == "Reports":

    st.header("Reports")

    st.caption(
        "Access and export your DataCraft processing reports."
    )

    has_validation_report = (
        st.session_state.validation_report is not None
    )

    has_cleaning_report = (
        st.session_state.cleaning_report is not None
    )

    col1, col2 = st.columns(2)

    col1.metric(
        "VALIDATION REPORT",
        "Available" if has_validation_report else "Not Available",
    )

    col2.metric(
        "CLEANING REPORT",
        "Available" if has_cleaning_report else "Not Available",
    )

    st.divider()

    if has_validation_report:

        st.subheader("Validation Report")

        validation_report = st.session_state.validation_report

        st.json(validation_report)

        validation_json = json.dumps(
            validation_report,
            indent=4,
            ensure_ascii=False,
            default=str,
        )

        st.download_button(
            "Download Validation Report",
            data=validation_json,
            file_name="datacraft_validation_report.json",
            mime="application/json",
        )

    else:

        st.info(
            "Run Data Validation to generate a validation report."
        )

    st.divider()

    if has_cleaning_report:

        st.subheader("Cleaning Report")

        cleaning_report = st.session_state.cleaning_report

        st.json(cleaning_report)

        cleaning_json = json.dumps(
            cleaning_report,
            indent=4,
            ensure_ascii=False,
            default=str,
        )

        st.download_button(
            "Download Cleaning Report",
            data=cleaning_json,
            file_name="datacraft_cleaning_report.json",
            mime="application/json",
        )

    else:

        st.info(
            "Run Data Cleaning to generate a cleaning report."
        )
