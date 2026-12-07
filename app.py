
"""Streamlit dashboard for semiconductor yield monitoring."""

import os

import pandas as pd
import plotly.express as px
import requests
import streamlit as st


BACKEND_URL = os.getenv(
    "BACKEND_URL", ""
).strip().rstrip("/")

st.set_page_config(
    page_title="SECOM Analytics",
    page_icon="📊",
    layout="wide",
)

st.title("SECOM Analytics")
st.caption(
    "Semiconductor Yield Monitoring & Process Analysis"
)

if not BACKEND_URL:
    st.error(
        "Backend URL is not configured. "
        "Please set the BACKEND_URL environment variable."
    )
    st.stop()

st.info(
    "Upload a SECOM CSV containing a Time column, "
    "a Pass/Fail label, and numeric process features. "
    "The dashboard summarizes manufacturing yield, "
    "weekly defect rates, candidate process features, "
    "and data quality. Feature rankings are exploratory "
    "and do not establish causal relationships."
)

st.sidebar.header("About this project")
st.sidebar.markdown(
    """
    **Dataset:** UCI SECOM

    **Purpose:** Manufacturing quality monitoring

    **Backend:** Python + FastAPI

    **Frontend:** Streamlit

    **Deployment:** Docker Compose
    """
)

st.header("1. Upload Manufacturing Data")

uploaded_file = st.file_uploader(
    "Upload a SECOM CSV file",
    type=["csv"],
)

if uploaded_file is None:
    st.info("Please upload a CSV file to begin.")
    st.stop()

file_bytes = uploaded_file.getvalue()
file_key = (uploaded_file.name, file_bytes)

if st.session_state.get("file_key") != file_key:
    st.session_state.pop("report", None)
    st.session_state["file_key"] = file_key

if st.button("Run Analysis", type="primary"):
    st.session_state.pop("report", None)

    with st.spinner("Analyzing manufacturing data..."):
        try:
            response = requests.post(
                f"{BACKEND_URL}/predict",
                files={
                    "file": (
                        uploaded_file.name,
                        file_bytes,
                        "text/csv",
                    )
                },
                timeout=60,
            )

            if response.status_code != 200:
                st.error(f"Analysis failed: {response.text}")
                st.stop()

            st.session_state["report"] = response.json()

        except requests.RequestException as error:
            st.error(f"Backend connection failed: {error}")
            st.stop()

if "report" not in st.session_state:
    st.stop()

report = st.session_state["report"]

st.success("Analysis completed successfully.")

# Overall yield
st.header("2. Yield Overview")

overview = report["overview"]

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Samples", f"{overview['total']:,}")
col2.metric("Yield Rate", f"{overview['yield_rate']:.2f}%")
col3.metric("Passed", f"{overview['passed']:,}")
col4.metric("Failed", f"{overview['failed']:,}")

left, right = st.columns(2)

with left:
    yield_data = pd.DataFrame(
        {
            "Result": ["Pass", "Fail"],
            "Count": [
                overview["passed"],
                overview["failed"],
            ],
        }
    )

    fig = px.pie(
        yield_data,
        names="Result",
        values="Count",
        hole=0.5,
        title="Pass / Fail Distribution",
        color="Result",
        color_discrete_map={
            "Pass": "#0D9488",
            "Fail": "#DC2626",
        },
    )

    st.plotly_chart(fig, use_container_width=True)

with right:
    st.subheader("Quality Summary")
    st.metric(
        "Defect Rate",
        f"{overview['defect_rate']:.2f}%",
    )
    st.dataframe(
        yield_data,
        hide_index=True,
        use_container_width=True,
    )

# Weekly defect rate
st.header("3. Weekly Defect Rate")

weekly = pd.DataFrame(report["weekly_trend"])

fig = px.line(
    weekly,
    x="week",
    y="defect_rate",
    markers=True,
    hover_data=["total", "failed"],
    labels={
        "week": "Week",
        "defect_rate": "Defect Rate (%)",
    },
)

fig.update_traces(line_color="#0D9488")

st.plotly_chart(fig, use_container_width=True)

with st.expander("View weekly statistics"):
    st.dataframe(
        weekly,
        hide_index=True,
        use_container_width=True,
    )

# Feature ranking
st.header("4. Top 10 Process Features")

st.caption(
    "Absolute Pass/Fail mean difference divided "
    "by the overall sample standard deviation."
)

features = pd.DataFrame(report["top_features"])

if features.empty:
    st.warning("No eligible features for comparison.")

else:
    features["feature"] = (
        "Feature " + features["feature"].astype(str)
    )

    fig = px.bar(
        features,
        x="score",
        y="feature",
        orientation="h",
        labels={
            "score": "Standardized Mean Difference",
            "feature": "Process Feature",
        },
        color_discrete_sequence=["#0D9488"],
    )

    fig.update_yaxes(autorange="reversed")

    st.plotly_chart(fig, use_container_width=True)

    st.dataframe(
        features,
        hide_index=True,
        use_container_width=True,
    )

st.info(
    "Feature rankings identify candidates for further "
    "investigation, not confirmed causes of defects."
)

# Data quality
st.header("5. Data Quality Report")

quality = report["data_quality"]

col1, col2, col3 = st.columns(3)

col1.metric(
    "Total Features",
    quality["feature_count"],
)
col2.metric(
    "Missing Rate",
    f"{quality['missing_rate']:.2f}%",
)
col3.metric(
    "Constant Features",
    quality["constant_features"],
)

quality_table = pd.DataFrame(
    {
        "Metric": [
            "Missing Values",
            "Duplicate Rows",
        ],
        "Value": [
            quality["missing_values"],
            quality["duplicate_rows"],
        ],
    }
)

st.dataframe(
    quality_table,
    hide_index=True,
    use_container_width=True,
)

st.divider()

st.caption(
    "UCI SECOM Dataset | 3R Course Final Project"
)
