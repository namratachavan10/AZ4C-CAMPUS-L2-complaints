
import streamlit as st
import pandas as pd
import plotly.express as px
import sys
from pathlib import Path

# ==================================================
# 1. PROJECT PATH
# ==================================================

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from reviews import load_reviews, classify


# ==================================================
# 2. PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="TiffinRocket Dashboard",
    page_icon="🍱",
    layout="wide"
)


# ==================================================
# 3. CUSTOM DASHBOARD DESIGN
# ==================================================

st.markdown("""
<style>
    .main {
        background-color: #f8fafc;
    }

    h1 {
        color: #1e293b;
    }

    h2, h3 {
        color: #334155;
    }

    [data-testid="stMetric"] {
        background-color: white;
        padding: 18px;
        border-radius: 12px;
        border: 1px solid #e2e8f0;
    }
</style>
""", unsafe_allow_html=True)


# ==================================================
# 4. DASHBOARD HEADER
# ==================================================

st.title("🍱 TiffinRocket")

st.subheader(
    "Customer Complaint Analytics Dashboard"
)

st.caption(
    "Analyze customer feedback, identify complaint "
    "patterns and understand customer sentiment."
)

st.divider()


# ==================================================
# 5. LOAD CUSTOMER REVIEWS
# ==================================================

try:
    rows = load_reviews()

    if not rows:
        st.warning("No customer reviews found.")
        st.stop()

    df = pd.DataFrame(rows)

except Exception as e:
    st.error(f"Error loading customer reviews: {e}")
    st.stop()


# Check required columns

required_columns = ["date", "text"]

for column in required_columns:
    if column not in df.columns:
        st.error(f"Missing required column: {column}")
        st.stop()


# ==================================================
# 6. CLASSIFY CUSTOMER REVIEWS
# ==================================================

if "theme" not in df.columns:
    df["theme"] = ""

if "sentiment" not in df.columns:
    df["sentiment"] = ""

missing = (
    df["theme"].isna()
    | df["sentiment"].isna()
    | df["theme"].astype(str).str.strip().eq("")
    | df["sentiment"].astype(str).str.strip().eq("")
)

if missing.any():

    results = classify(
        df.loc[missing, "text"]
        .fillna("")
        .astype(str)
        .tolist()
    )

    df.loc[missing, "theme"] = [
        result["theme"] for result in results
    ]

    df.loc[missing, "sentiment"] = [
        result["sentiment"] for result in results
    ]


# ==================================================
# 7. DATA CLEANING
# ==================================================

df["date"] = pd.to_datetime(
    df["date"],
    errors="coerce"
)

df["text"] = (
    df["text"]
    .fillna("")
    .astype(str)
)

df = df.dropna(subset=["date"]).copy()

df["theme"] = df["theme"].fillna("other")

df["sentiment"] = df["sentiment"].fillna("neutral")

if df.empty:
    st.warning("No valid review records available.")
    st.stop()


# ==================================================
# 8. SIDEBAR FILTERS
# ==================================================

st.sidebar.title("🔍 Dashboard Filters")

st.sidebar.markdown(
    "Filter customer reviews below."
)

themes = ["All"] + sorted(
    df["theme"].unique().tolist()
)

selected_theme = st.sidebar.selectbox(
    "Select Complaint Theme",
    themes
)

sentiments = ["All"] + sorted(
    df["sentiment"].unique().tolist()
)

selected_sentiment = st.sidebar.selectbox(
    "Select Sentiment",
    sentiments
)

min_date = df["date"].min().date()
max_date = df["date"].max().date()

selected_dates = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)


# ==================================================
# 9. APPLY FILTERS
# ==================================================

filtered = df.copy()

if selected_theme != "All":

    filtered = filtered[
        filtered["theme"] == selected_theme
    ]

if selected_sentiment != "All":

    filtered = filtered[
        filtered["sentiment"] == selected_sentiment
    ]

if isinstance(selected_dates, (tuple, list)):

    if len(selected_dates) == 2:

        start_date, end_date = selected_dates

        filtered = filtered[
            (filtered["date"].dt.date >= start_date)
            & (filtered["date"].dt.date <= end_date)
        ]

    elif len(selected_dates) == 1:

        filtered = filtered[
            filtered["date"].dt.date == selected_dates[0]
        ]


# ==================================================
# 10. OVERVIEW METRICS
# ==================================================

st.header("📊 Overview")

col1, col2, col3, col4 = st.columns(4)

total_reviews = len(filtered)

negative_reviews = len(
    filtered[
        filtered["sentiment"] == "negative"
    ]
)

positive_reviews = len(
    filtered[
        filtered["sentiment"] == "positive"
    ]
)

complaint_themes = filtered["theme"].nunique()

col1.metric(
    "Total Reviews",
    f"{total_reviews:,}"
)

col2.metric(
    "Negative Reviews",
    f"{negative_reviews:,}"
)

col3.metric(
    "Positive Reviews",
    f"{positive_reviews:,}"
)

col4.metric(
    "Complaint Themes",
    complaint_themes
)

if total_reviews > 0:

    negative_percentage = (
        negative_reviews / total_reviews
    ) * 100

    st.caption(
        f"Negative Review Percentage: "
        f"{negative_percentage:.1f}%"
    )

st.divider()


# ==================================================
# 11. COMPLAINT ANALYSIS
# ==================================================

st.header("📈 Complaint Analysis")

if filtered.empty:

    st.info(
        "No reviews available for the selected filters."
    )

else:

    col1, col2 = st.columns(2)

    # Theme bar chart

    with col1:

        theme_counts = (
            filtered["theme"]
            .value_counts()
            .reset_index()
        )

        theme_counts.columns = [
            "Theme",
            "Count"
        ]

        fig_theme = px.bar(
            theme_counts,
            x="Theme",
            y="Count",
            title="Customer Reviews by Theme",
            color="Count",
            text="Count",
            template="plotly_white"
        )

        fig_theme.update_layout(
            xaxis_title="Complaint Theme",
            yaxis_title="Number of Reviews",
            showlegend=False
        )

        st.plotly_chart(
            fig_theme,
            width="stretch"
        )

    # Sentiment pie chart

    with col2:

        sentiment_counts = (
            filtered["sentiment"]
            .value_counts()
            .reset_index()
        )

        sentiment_counts.columns = [
            "Sentiment",
            "Count"
        ]

        fig_sentiment = px.pie(
            sentiment_counts,
            names="Sentiment",
            values="Count",
            title="Customer Sentiment Distribution",
            hole=0.45,
            template="plotly_white"
        )

        st.plotly_chart(
            fig_sentiment,
            width="stretch"
        )


# ==================================================
# 12. WEEKLY COMPLAINT TREND ANALYSIS
# ==================================================

st.divider()

st.header("📅 Weekly Complaint Trend Analysis")

weekly_data = filtered[
    (filtered["sentiment"] == "negative")
    & (filtered["theme"] != "other")
].copy()

if not weekly_data.empty:

    # Convert dates into weekly groups

    weekly_data["Week"] = (
        weekly_data["date"]
        .dt.to_period("W-SUN")
        .dt.start_time
    )

    # Calculate complaints by week and theme

    weekly_summary = (
        weekly_data.groupby(
            ["Week", "theme"]
        )
        .size()
        .reset_index(name="Complaints")
    )

    # Interactive line chart

    fig_weekly = px.line(
        weekly_summary,
        x="Week",
        y="Complaints",
        color="theme",
        markers=True,
        title="Weekly Negative Complaints by Category",
        template="plotly_white"
    )

    fig_weekly.update_layout(
        xaxis_title="Week Starting",
        yaxis_title="Number of Complaints",
        legend_title="Complaint Category",
        hovermode="x unified"
    )

    st.plotly_chart(
        fig_weekly,
        width="stretch"
    )

    # Calculate total complaints per week

    total_weekly = (
        weekly_data.groupby("Week")
        .size()
        .reset_index(name="Total")
    )

    # Find week with highest complaints

    highest_week = total_weekly.loc[
        total_weekly["Total"].idxmax()
    ]

    st.success(
        f"Highest complaints: {highest_week['Total']} "
        f"during the week starting "
        f"{highest_week['Week'].strftime('%d %b %Y')}"
    )

    # Weekly summary table

    st.subheader("Weekly Complaint Summary")

    weekly_display = weekly_summary.sort_values(
        ["Week", "Complaints"],
        ascending=[False, False]
    ).copy()

    weekly_display["Week"] = (
        weekly_display["Week"].dt.strftime("%d %b %Y")
    )

    st.dataframe(
        weekly_display,
        hide_index=True,
        width="stretch"
    )

else:

    st.info(
        "No negative complaints found for the selected filters."
    )


# ==================================================
# 13. TOP CUSTOMER COMPLAINTS
# ==================================================

st.divider()

st.header("🏆 Top Complaint Categories")

if not filtered.empty:

    complaint_counts = (
        filtered[
            (filtered["sentiment"] == "negative")
            & (filtered["theme"] != "other")
        ]["theme"]
        .value_counts()
        .head(5)
        .reset_index()
    )

    complaint_counts.columns = [
        "Complaint Theme",
        "Total Complaints"
    ]

    if not complaint_counts.empty:

        st.dataframe(
            complaint_counts,
            hide_index=True,
            width="stretch"
        )

    else:

        st.info("No complaint categories available.")


# ==================================================
# 14. CUSTOMER REVIEW DATA
# ==================================================

st.divider()

st.header("📝 Customer Reviews")

if not filtered.empty:

    review_display = filtered[
        ["date", "text", "theme", "sentiment"]
    ].sort_values(
        by="date",
        ascending=False
    ).copy()

    review_display["date"] = (
        review_display["date"].dt.strftime("%d %b %Y")
    )

    st.dataframe(
        review_display,
        hide_index=True,
        width="stretch"
    )

else:

    st.info("No customer reviews to display.")


# ==================================================
# 15. DOWNLOAD FILTERED REVIEWS
# ==================================================

st.divider()

st.header("📥 Download Report")

csv_data = filtered.to_csv(
    index=False
).encode("utf-8-sig")

st.download_button(
    label="Download Customer Reviews CSV",
    data=csv_data,
    file_name="tiffinrocket_customer_reviews.csv",
    mime="text/csv"
)


# ==================================================
# 16. FOOTER
# ==================================================

st.divider()

st.caption(
    "TiffinRocket | Customer Complaint Analytics "
    "Dashboard | Developed using Python, Streamlit, "
    "Pandas and Plotly."
)
