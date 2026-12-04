
import sys
from pathlib import Path
from datetime import datetime
from xml.sax.saxutils import escape

import pandas as pd

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
)

# --------------------------------------------------
# PROJECT PATHS
# --------------------------------------------------

ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "reviews.csv"
OUTPUT_FILE = ROOT / "reports" / "tiffinrocket_report.pdf"

sys.path.insert(0, str(ROOT))

from reviews import classify


# --------------------------------------------------
# LOAD AND PREPARE DATA
# --------------------------------------------------

def load_data():
    if not DATA_FILE.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATA_FILE}"
        )

    df = pd.read_csv(DATA_FILE)

    required_columns = ["text", "date"]

    for column in required_columns:
        if column not in df.columns:
            raise ValueError(
                f"Required column '{column}' is missing from reviews.csv"
            )

    df["text"] = df["text"].fillna("").astype(str)
    df["date"] = pd.to_datetime(df["date"], errors="coerce")

    predictions = classify(df["text"].tolist())

    if "theme" not in df.columns:
        df["theme"] = None

    if "sentiment" not in df.columns:
        df["sentiment"] = None

    for index, prediction in enumerate(predictions):
        if pd.isna(df.at[index, "theme"]) or str(
            df.at[index, "theme"]
        ).strip() == "":
            df.at[index, "theme"] = prediction["theme"]

        if pd.isna(df.at[index, "sentiment"]) or str(
            df.at[index, "sentiment"]
        ).strip() == "":
            df.at[index, "sentiment"] = prediction["sentiment"]

    df["theme"] = df["theme"].fillna("other").astype(str)
    df["sentiment"] = (
        df["sentiment"].fillna("neutral").astype(str).str.lower()
    )

    df = df.dropna(subset=["date"])

    return df


# --------------------------------------------------
# PDF FORMATTING HELPERS
# --------------------------------------------------

styles = getSampleStyleSheet()

styles.add(ParagraphStyle(
    name="ReportTitle",
    parent=styles["Title"],
    fontSize=24,
    leading=30,
    alignment=TA_CENTER,
    textColor=colors.HexColor("#17365D"),
    spaceAfter=8,
))

styles.add(ParagraphStyle(
    name="SectionHeading",
    parent=styles["Heading2"],
    fontSize=15,
    leading=19,
    textColor=colors.HexColor("#17365D"),
    spaceBefore=12,
    spaceAfter=8,
))

styles.add(ParagraphStyle(
    name="SmallText",
    parent=styles["BodyText"],
    fontSize=8,
    leading=11,
))

styles.add(ParagraphStyle(
    name="CoverSubtitle",
    parent=styles["Normal"],
    fontSize=12,
    alignment=TA_CENTER,
    textColor=colors.HexColor("#555555"),
    spaceAfter=15,
))


def make_table(data, widths=None):
    table = Table(
        data,
        colWidths=widths,
        repeatRows=1,
        hAlign="LEFT"
    )

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0),
         colors.HexColor("#17365D")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("LEADING", (0, 0), (-1, -1), 11),
        ("GRID", (0, 0), (-1, -1), 0.4,
         colors.HexColor("#CCCCCC")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [colors.white, colors.HexColor("#F2F6FA")]),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))

    return table


def page_footer(canvas, document):
    canvas.saveState()

    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.grey)

    canvas.drawString(
        20 * mm,
        12 * mm,
        "TiffinRocket | Customer Complaint Analytics"
    )

    canvas.drawRightString(
        A4[0] - 20 * mm,
        12 * mm,
        f"Page {document.page}"
    )

    canvas.restoreState()


# --------------------------------------------------
# GENERATE PDF
# --------------------------------------------------

def generate_report():

    df = load_data()

    total_reviews = len(df)

    negative_reviews = df[
        df["sentiment"] == "negative"
    ]

    positive_reviews = df[
        df["sentiment"] == "positive"
    ]

    neutral_reviews = df[
        df["sentiment"] == "neutral"
    ]

    complaint_reviews = negative_reviews[
        negative_reviews["theme"].str.lower() != "other"
    ]

    negative_percentage = (
        len(negative_reviews) / total_reviews * 100
        if total_reviews else 0
    )

    # Weekly complaint analysis
    weekly_data = complaint_reviews.copy()

    weekly_data["week_start"] = (
        weekly_data["date"]
        .dt.to_period("W-SUN")
        .dt.start_time
    )

    weekly_summary = (
        weekly_data
        .groupby(["week_start", "theme"])
        .size()
        .reset_index(name="complaints")
    )

    # Top complaint categories
    top_categories = (
        complaint_reviews["theme"]
        .value_counts()
        .head(10)
    )

    # --------------------------------------------------
    # CREATE DOCUMENT
    # --------------------------------------------------

    document = SimpleDocTemplate(
        str(OUTPUT_FILE),
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=20 * mm,
        bottomMargin=22 * mm,
    )

    story = []

    # COVER / TITLE
    story.append(Spacer(1, 25 * mm))
    story.append(Paragraph(
        "TIFFINROCKET",
        styles["ReportTitle"]
    ))

    story.append(Paragraph(
        "Customer Complaint Analytics Report",
        styles["CoverSubtitle"]
    ))

    story.append(Paragraph(
        f"Generated on: {datetime.now().strftime('%d %B %Y, %I:%M %p')}",
        styles["CoverSubtitle"]
    ))

    story.append(Spacer(1, 10 * mm))

    story.append(Paragraph(
        "This report summarizes customer feedback, "
        "sentiment, complaint categories, and weekly "
        "complaint trends from the available dataset.",
        styles["BodyText"]
    ))

    story.append(Spacer(1, 15 * mm))

    story.append(Paragraph(
        "1. Dataset Overview",
        styles["SectionHeading"]
    ))

    overview = [
        ["Metric", "Value"],
        ["Total Reviews", str(total_reviews)],
        ["Negative Reviews", str(len(negative_reviews))],
        ["Positive Reviews", str(len(positive_reviews))],
        ["Neutral Reviews", str(len(neutral_reviews))],
        ["Complaint Reviews", str(len(complaint_reviews))],
        ["Negative Review Percentage",
         f"{negative_percentage:.1f}%"],
    ]

    story.append(make_table(
        overview,
        widths=[85 * mm, 65 * mm]
    ))

    # --------------------------------------------------
    # TOP COMPLAINT CATEGORIES
    # --------------------------------------------------

    story.append(Paragraph(
        "2. Top Complaint Categories",
        styles["SectionHeading"]
    ))

    category_table = [["Complaint Theme", "Number of Complaints"]]

    for theme, count in top_categories.items():
        category_table.append([str(theme), str(count)])

    if len(category_table) == 1:
        category_table.append(["No complaint data", "0"])

    story.append(make_table(
        category_table,
        widths=[85 * mm, 65 * mm]
    ))

    # --------------------------------------------------
    # WEEKLY REPORT
    # --------------------------------------------------

    story.append(Paragraph(
        "3. Weekly Complaint Summary",
        styles["SectionHeading"]
    ))

    weekly_table = [
        ["Week Starting", "Complaint Theme", "Complaints"]
    ]

    for _, row in weekly_summary.iterrows():
        weekly_table.append([
            row["week_start"].strftime("%d %b %Y"),
            str(row["theme"]),
            str(row["complaints"]),
        ])

    if len(weekly_table) == 1:
        weekly_table.append(["No weekly data", "-", "0"])

    story.append(make_table(
        weekly_table,
        widths=[48 * mm, 65 * mm, 35 * mm]
    ))

    # Highest complaint week
    if not weekly_data.empty:
        weekly_totals = weekly_data.groupby("week_start").size()
        highest_week = weekly_totals.idxmax()
        highest_count = int(weekly_totals.max())

        story.append(Spacer(1, 5 * mm))
        story.append(Paragraph(
            f"<b>Highest complaint week:</b> "
            f"{highest_week.strftime('%d %B %Y')} "
            f"with {highest_count} complaints.",
            styles["BodyText"]
        ))

    # --------------------------------------------------
    # CUSTOMER REVIEW EXAMPLES
    # --------------------------------------------------

    story.append(Paragraph(
        "4. Sample Negative Customer Reviews",
        styles["SectionHeading"]
    ))

    sample_table = [
        ["Complaint Theme", "Customer Review"]
    ]

    for theme in top_categories.head(5).index:
        examples = complaint_reviews[
            complaint_reviews["theme"] == theme
        ]

        if not examples.empty:
            review_text = str(examples.iloc[0]["text"])
            sample_table.append([
                str(theme),
                Paragraph(escape(review_text[:250]), styles["SmallText"])
            ])

    if len(sample_table) == 1:
        sample_table.append(["No examples", "-"])

    story.append(make_table(
        sample_table,
        widths=[45 * mm, 105 * mm]
    ))

    # --------------------------------------------------
    # MODEL COMPARISON
    # --------------------------------------------------

    story.append(Paragraph(
        "5. Machine Learning Model Comparison",
        styles["SectionHeading"]
    ))

    story.append(Paragraph(
        "The following values are from the local model "
        "comparison experiment run for this project.",
        styles["SmallText"]
    ))

    model_table = [
        ["Metric", "Keyword Rules", "Multinomial Naive Bayes"],
        ["Theme Accuracy", "57.33%", "80.67%"],
        ["Sentiment Accuracy", "62.00%", "88.00%"],
        ["Prediction Time / 1000 Reviews",
         "0.5739 seconds", "0.0644 seconds"],
        ["Execution Cost", "Rs. 0", "Rs. 0"],
    ]

    story.append(Spacer(1, 3 * mm))
    story.append(make_table(
        model_table,
        widths=[55 * mm, 45 * mm, 55 * mm]
    ))

    story.append(Spacer(1, 5 * mm))

    story.append(Paragraph(
        "<b>Recommended approach:</b> Multinomial Naive Bayes. "
        "In this experiment, it achieved higher theme and "
        "sentiment accuracy than the keyword-based approach.",
        styles["BodyText"]
    ))

    # --------------------------------------------------
    # CONCLUSION
    # --------------------------------------------------

    story.append(Paragraph(
        "6. Conclusion",
        styles["SectionHeading"]
    ))

    story.append(Paragraph(
        "The TiffinRocket complaint analytics system helps "
        "organize customer feedback into meaningful themes "
        "and sentiment categories. Weekly summaries help "
        "identify recurring service problems. The model "
        "comparison indicates that Multinomial Naive Bayes "
        "performed better in the recorded experiment. "
        "These insights can help the business prioritize "
        "improvements in food quality, delivery, staff "
        "behaviour, pricing, and app performance.",
        styles["BodyText"]
    ))

    # BUILD PDF
    document.build(
        story,
        onFirstPage=page_footer,
        onLaterPages=page_footer
    )

    print("\n======================================")
    print(" TIFFINROCKET PDF REPORT GENERATED")
    print("======================================")
    print(f"Report saved at:\n{OUTPUT_FILE}")
    print(f"\nTotal reviews: {total_reviews}")
    print(f"Negative reviews: {len(negative_reviews)}")
    print(f"Complaint reviews: {len(complaint_reviews)}")
    print("\nOpen the reports folder to view your PDF.")


if __name__ == "__main__":
    generate_report()
