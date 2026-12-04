
"""Theme and sentiment for TiffinRocket reviews, and the weekly report."""

from __future__ import annotations

import csv
import re
from pathlib import Path
from collections import Counter
from datetime import date, timedelta

THEMES = (
    "late_delivery",
    "cold_food",
    "wrong_item",
    "rude_staff",
    "price",
    "app_issue",
    "other",
)

SENTIMENTS = ("positive", "negative", "neutral")

DATA = Path(__file__).resolve().parents[1] / "data" / "reviews.csv"


def load_reviews(path: str | Path = DATA) -> list[dict]:
    """Load every row from reviews.csv as a dictionary."""
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


# Keywords for identifying complaint themes.
THEME_KEYWORDS = {
    "late_delivery": [
        "late", "delay", "delayed", "waiting", "waited",
        "hour late", "minutes late", "not delivered",
        "never arrived", "delivery time", "too long",
        "rider took", "still waiting",
    ],

    "cold_food": [
        "cold food", "food was cold", "food is cold",
        "cold", "not hot", "ice cold", "lukewarm",
        "freezing", "went cold", "thanda",
    ],

    "wrong_item": [
        "wrong item", "wrong order", "incorrect item",
        "missing item", "missing items", "forgot my",
        "not what i ordered", "different item",
        "item missing", "items missing",
    ],

    "rude_staff": [
        "rude", "unprofessional", "staff attitude",
        "driver was rude", "delivery person was rude",
        "spoke rudely", "bad behaviour", "bad behavior",
        "shouted", "disrespectful", "bad attitude",
    ],

    "price": [
        "overpriced", "too expensive", "price",
        "charged extra", "extra charge", "hidden charge",
        "costly", "expensive", "too costly",
    ],

    "app_issue": [
        "app crash", "app crashed", "app not working",
        "app issue", "payment failed", "payment failure",
        "unable to login", "can't login", "cannot login",
        "unable to order", "app error", "technical issue",
        "app hang", "login problem",
    ],
}


NEGATIVE_WORDS = [
    "bad", "worst", "poor", "terrible", "awful",
    "disappointed", "disappointing", "unhappy",
    "angry", "annoyed", "frustrated", "hate",
    "never", "not good", "not happy", "problem",
    "issue", "late", "delay", "cold", "wrong",
    "missing", "rude", "expensive", "overpriced",
    "failed", "broken", "waste", "pathetic",
    "useless", "unacceptable",

    # Additional negative words
    "shouted", "shout", "crashed", "crash",
    "freezing", "freezed", "stale", "horrible",
    "worst experience", "bad experience",
]

POSITIVE_WORDS = [
    "good", "great", "excellent", "amazing",
    "awesome", "delicious", "fresh", "tasty",
    "perfect", "love", "loved", "happy",
    "satisfied", "quick", "fast", "friendly",
    "wonderful", "fantastic", "best", "nice",
    "yummy",
]


def _normalise(text: str) -> str:
    """Convert review text into lowercase normalized text."""
    return re.sub(r"\s+", " ", str(text or "").lower()).strip()


def _contains_phrase(text: str, phrase: str) -> bool:
    """Check whether a keyword exists as a complete phrase."""
    pattern = r"(?<!\w)" + re.escape(phrase) + r"(?!\w)"
    return re.search(pattern, text) is not None


def _sentiment(text: str, theme: str) -> str:
    """Identify whether a customer review is positive, negative or neutral."""

    text = _normalise(text)

    # Detect common sarcastic expressions.
    sarcasm_patterns = [
        r"\bgreat\b.*\b(late|delay|waiting|cold|wrong)\b",
        r"\bwonderful\b.*\b(late|delay|cold|wrong)\b",
        r"\bexcellent\b.*\b(late|delay|cold|wrong)\b",
        r"\bthanks\b.*\b(late|wrong|missing)\b",
        r"\bgood job\b.*\b(late|wrong|missing)\b",
    ]

    if any(re.search(pattern, text) for pattern in sarcasm_patterns):
        return "negative"

    negative_count = sum(
        1 for word in NEGATIVE_WORDS
        if _contains_phrase(text, word)
    )

    positive_count = sum(
        1 for word in POSITIVE_WORDS
        if _contains_phrase(text, word)
    )

    # A complaint theme generally indicates negative sentiment.
    if theme != "other" and negative_count > 0:
        return "negative"

    if negative_count > positive_count:
        return "negative"

    if positive_count > negative_count:
        return "positive"

    return "neutral"


def classify(texts: list[str]) -> list[dict]:
    """
    Return one theme and sentiment prediction for each review.

    The first-mentioned complaint theme is selected.
    """

    results = []

    for original_text in texts:
        text = _normalise(original_text)

        found_theme = "other"
        earliest_position = len(text) + 1

        # Identify the first-mentioned complaint.
        for theme, keywords in THEME_KEYWORDS.items():
            for keyword in keywords:

                match = re.search(
                    r"(?<!\w)" + re.escape(keyword) + r"(?!\w)",
                    text
                )

                if match:
                    position = match.start()

                    if position < earliest_position:
                        earliest_position = position
                        found_theme = theme

        sentiment = _sentiment(text, found_theme)

        results.append({
            "theme": found_theme,
            "sentiment": sentiment,
        })

    return results


def weekly_report(
    reviews: list[dict],
    week_start: str
) -> list[dict]:
    """
    Return the top three negative complaint themes for one week.

    The week includes week_start and the following six days.
    """

    start = date.fromisoformat(week_start)
    end = start + timedelta(days=6)

    theme_counts = Counter()
    examples = {}

    for index, review in enumerate(reviews):

        review_date = date.fromisoformat(review["date"])

        # Ignore reviews outside the selected week.
        if not start <= review_date <= end:
            continue

        # Use existing labels when both are available.
        if review.get("theme") and review.get("sentiment"):

            theme = review["theme"]
            sentiment = review["sentiment"]

        else:
            prediction = classify([
                review.get("text", "")
            ])[0]

            theme = prediction["theme"]
            sentiment = prediction["sentiment"]

        # Ignore positive, neutral and other reviews.
        if sentiment != "negative" or theme == "other":
            continue

        theme_counts[theme] += 1

        # Select the earliest example for each theme.
        candidate = (
            review_date,
            index,
            review.get("text", "")
        )

        if (
            theme not in examples
            or candidate[:2] < examples[theme][:2]
        ):
            examples[theme] = candidate

    # Sort by count descending and theme alphabetically.
    sorted_themes = sorted(
        theme_counts,
        key=lambda theme: (-theme_counts[theme], theme)
    )

    report = []

    for theme in sorted_themes[:3]:

        report.append({
            "theme": theme,
            "count": theme_counts[theme],
            "example": examples[theme][2],
        })

    return report
