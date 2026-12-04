from reviews import classify, weekly_report

def test_empty_review_list():
    assert classify([]) == []

def test_classifies_cold_food():
    result = classify(["The biryani was ice cold"])
    assert result[0]["theme"] == "cold_food"
    assert result[0]["sentiment"] == "negative"

def test_classifies_rude_staff():
    result = classify(["The rider shouted at me"])
    assert result[0]["theme"] == "rude_staff"
    assert result[0]["sentiment"] == "negative"

def test_classifies_app_issue():
    result = classify(["The app crashed during payment"])
    assert result[0]["theme"] == "app_issue"
    assert result[0]["sentiment"] == "negative"

def test_classifies_positive_review():
    result = classify(["Loved the delicious biryani"])
    assert result[0]["theme"] == "other"
    assert result[0]["sentiment"] == "positive"

def test_classifies_neutral_review():
    result = classify(["The food was okay"])
    assert result[0]["theme"] == "other"
    assert result[0]["sentiment"] == "neutral"

def test_classifies_sarcastic_review():
    result = classify(["Great, only 90 minutes late"])
    assert result[0]["theme"] == "late_delivery"
    assert result[0]["sentiment"] == "negative"

def test_weekly_report_excludes_positive_and_other_reviews():
    reviews = [
        {
            "date": "2026-10-05",
            "text": "Late delivery",
            "theme": "late_delivery",
            "sentiment": "negative",
        },
        {
            "date": "2026-10-06",
            "text": "Excellent food",
            "theme": "other",
            "sentiment": "positive",
        },
        {
            "date": "2026-10-07",
            "text": "Cold food",
            "theme": "cold_food",
            "sentiment": "negative",
        },
    ]

    result = weekly_report(reviews, "2026-10-05")

    assert len(result) == 2
    assert result[0]["theme"] == "cold_food"
    assert result[1]["theme"] == "late_delivery"

def test_weekly_report_uses_earliest_example():
    reviews = [
        {
            "date": "2026-10-07",
            "text": "Second cold food complaint",
            "theme": "cold_food",
            "sentiment": "negative",
        },
        {
            "date": "2026-10-05",
            "text": "First cold food complaint",
            "theme": "cold_food",
            "sentiment": "negative",
        },
    ]

    result = weekly_report(reviews, "2026-10-05")

    assert result[0]["count"] == 2
    assert result[0]["example"] == "First cold food complaint"

def test_weekly_report_ignores_reviews_outside_the_week():
    reviews = [
        {
            "date": "2026-10-04",
            "text": "Late delivery",
            "theme": "late_delivery",
            "sentiment": "negative",
        },
        {
            "date": "2026-10-05",
            "text": "Cold food",
            "theme": "cold_food",
            "sentiment": "negative",
        },
        {
            "date": "2026-10-12",
            "text": "Rude rider",
            "theme": "rude_staff",
            "sentiment": "negative",
        },
    ]

    result = weekly_report(reviews, "2026-10-05")

    assert len(result) == 1
    assert result[0]["theme"] == "cold_food"
    assert result[0]["count"] == 1