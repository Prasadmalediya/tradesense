"""DataPulse entrypoint: a local single-user Streamlit workspace."""

from datetime import date, timedelta
from pathlib import Path
import hashlib
import uuid
import streamlit as st
from dotenv import load_dotenv
from src.ai_service import AIConfig
from src.analytics import available, filter_data
from src.models import CleaningOptions
from src.pipeline import build_workspace, analyze
from src.schema import suggest_mapping
from src.sample_data import generate_demo
from ui import (
    dashboard,
    data_explorer,
    analytics_page,
    anomaly_page,
    insights_page,
    report_page,
    settings_page,
    upload_review,
)
from ui.components import inject_style, heading
from utils.validators import DataPulseError

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env", override=False)
st.set_page_config(
    page_title="DataPulse · Sales Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="auto",
)


def install_workspace(workspace):
    st.session_state["workspace"] = workspace
    st.session_state["revision"] = uuid.uuid4().hex
    for key in ["pending", "analysis_cache", "report_outputs", "ai_narratives"]:
        st.session_state.pop(key, None)


def create_demo():
    raw = generate_demo(
        int(st.session_state["demo_rows"]), int(st.session_state["demo_seed"]), date.today()
    )
    mapping, _ = suggest_mapping(raw.columns)
    install_workspace(
        build_workspace(raw, "Synthetic commerce demo", mapping, CleaningOptions(), synthetic=True)
    )


def sidebar():
    with st.sidebar:
        st.markdown(
            '<div class="dp-brand"><svg viewBox="0 0 32 32" fill="none" aria-hidden="true"><path d="M2 18h6l4-11 6 19 4-12 3 4h5" stroke="white" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/></svg><div><strong>DATAPULSE</strong><span>AUTOMATED SALES INTELLIGENCE</span></div></div>',
            unsafe_allow_html=True,
        )
        st.caption("YOUR WORKSPACE")
        page = st.radio(
            "Navigation",
            [
                "Dashboard",
                "Data Explorer",
                "Analytics",
                "Anomalies",
                "Insights",
                "Reports",
                "Settings",
            ],
            label_visibility="collapsed",
            key="navigation",
        )
        st.divider()
        st.caption("BRING YOUR DATA")
        uploaded = st.file_uploader(
            "Upload CSV / Excel",
            type=["csv", "xlsx"],
            help="Local processing. Up to 10 MB; review column mapping before analysis.",
        )
        if uploaded is not None:
            content = uploaded.getvalue()
            token = hashlib.sha256(content + uploaded.name.encode()).hexdigest()
            if token != st.session_state.get("last_upload"):
                st.session_state["last_upload"] = token
                st.session_state["pending"] = {
                    "content": content,
                    "name": Path(uploaded.name).name,
                    "token": token,
                }
        if st.button("Generate Demo Dataset", use_container_width=True):
            with st.spinner("Creating synthetic records…"):
                create_demo()
        mode = "AI-ASSISTED ANALYTICS" if AIConfig.from_environment().enabled else "LOCAL ANALYTICS"
        st.markdown(f'<div class="mode-tag">MODE: {mode}</div>', unsafe_allow_html=True)
        st.markdown(
            '<div class="side-note">Your files. Your workspace.<br>Local analysis with no automatic uploads.</div>',
            unsafe_allow_html=True,
        )
    return page


def selected_analysis(workspace):
    data = workspace.cleaned.data
    revision = st.session_state["revision"]
    with st.sidebar:
        st.divider()
        st.caption("ANALYSIS SCOPE")
        start = end = None
        dated = available(data, "date")
        timeframe = st.selectbox(
            "Date range",
            [
                "All data",
                "Today",
                "Last 7 days",
                "Last 30 days",
                "Last 90 days",
                "This year",
                "Custom date range",
            ],
            disabled=not dated,
            key=f"range-{revision}",
        )
        if dated:
            st.caption(
                f"Observed: {data['date'].min():%d %b %Y} – {data['date'].max():%d %b %Y}. Presets use today's calendar date."
            )
            today = date.today()
            if timeframe == "Today":
                start = end = today
            elif timeframe.startswith("Last"):
                end = today
                start = today - timedelta(days=int(timeframe.split()[1]) - 1)
            elif timeframe == "This year":
                start, end = date(today.year, 1, 1), today
            elif timeframe == "Custom date range":
                chosen = st.date_input(
                    "Custom dates",
                    value=(data["date"].min().date(), data["date"].max().date()),
                    key=f"dates-{revision}",
                )
                if len(chosen) == 2:
                    start, end = chosen
                else:
                    st.info("Choose an end date to apply the custom range.")
        else:
            st.caption("Date filters are unavailable without a usable date column.")
        frequency = st.selectbox(
            "Trend interval", ["Daily", "Weekly", "Monthly"], disabled=not dated
        )
        categories, products = [], []
        with st.expander("Product and category filters"):
            if available(data, "category"):
                categories = st.multiselect(
                    "Categories",
                    sorted(data["category"].dropna().unique()),
                    key=f"categories-{revision}",
                )
            if available(data, "product"):
                products = st.multiselect(
                    "Products",
                    sorted(data["product"].dropna().unique()),
                    key=f"products-{revision}",
                )
        currency = st.session_state["currency"]
    key = (revision, str(start), str(end), tuple(categories), tuple(products), frequency, currency)
    cached = st.session_state.get("analysis_cache")
    if not cached or cached[0] != key:
        with st.spinner("Calculating your sales intelligence…"):
            filtered = filter_data(data, start, end, products, categories)
            result = analyze(filtered, frequency, currency)
            st.session_state["analysis_cache"] = (key, result)
    result = st.session_state["analysis_cache"][1]
    return key, result


def welcome():
    heading(
        "Welcome to your data workspace.",
        "A practical sales intelligence engine, ready when you are.",
    )
    st.markdown(
        '<div class="welcome-hero"><div class="eyebrow">FROM SPREADSHEET TO SIGNAL</div><h2>Turn raw sales data into automated insights.</h2><p>Clean the noise. Understand performance. Spot unusual patterns. Start with your own file or explore a fully synthetic demo.</p></div>',
        unsafe_allow_html=True,
    )
    if st.button("Explore the demo", type="primary"):
        with st.spinner("Creating a synthetic workspace…"):
            create_demo()
        st.rerun()
    st.caption("No API key or account required. Upload a CSV or Excel file from the sidebar.")
    columns = st.columns(3)
    for column, number, title, body in zip(
        columns,
        ["01 / PREPARE", "02 / UNDERSTAND", "03 / SHARE WHEN READY"],
        ["See every cleaning change", "Explain the unusual", "Keep the evidence"],
        [
            "Review columns, formats, missing values, and an auditable change log.",
            "Explore sales KPIs and statistical candidates with clear baselines.",
            "Generate a PDF report or export CSV, Excel, JSON, and Markdown locally.",
        ],
    ):
        with column.container(border=True):
            st.caption(number)
            st.subheader(title)
            st.write(body)


def main():
    for key, value in {"currency": "INR", "demo_rows": 2400, "demo_seed": 42}.items():
        st.session_state.setdefault(key, value)
    inject_style()
    page = sidebar()
    if st.session_state.get("pending"):
        upload_review.render(st.session_state["pending"], install_workspace)
        return
    if page == "Settings":
        settings_page.render()
        return
    workspace = st.session_state.get("workspace")
    if workspace is None:
        welcome()
        return
    if workspace.synthetic:
        st.caption("SYNTHETIC DEMO DATA · fictional products, locations, and customer identifiers")
    else:
        st.text("Dataset: " + workspace.name)
    key, analysis = selected_analysis(workspace)
    if analysis.data.empty:
        heading(
            "No records in this selection.",
            "Adjust the date, category, or product filters in the sidebar.",
        )
        st.info(
            "No zero-valued KPIs are fabricated for an empty result. Your original dataset remains available."
        )
        return
    pages = {
        "Dashboard": dashboard.render,
        "Data Explorer": data_explorer.render,
        "Analytics": analytics_page.render,
        "Anomalies": anomaly_page.render,
    }
    if page in pages:
        pages[page](workspace, analysis)
    elif page == "Insights":
        insights_page.render(workspace, analysis, key)
    elif page == "Reports":
        report_page.render(workspace, analysis, key)


try:
    main()
except DataPulseError as error:
    st.error(str(error))
except Exception:
    st.error(
        "This operation could not be completed. Try a fresh file or a smaller selection. Your source file has not been modified."
    )
