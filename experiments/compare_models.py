
import csv
import sys
import time
from pathlib import Path

from sklearn.feature_extraction.text import CountVectorizer
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
from sklearn.metrics import accuracy_score

# Project directory
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from reviews import classify

DATA = ROOT / "data" / "reviews.csv"


# --------------------------------------------------
# 1. LOAD LABELLED DATA
# --------------------------------------------------

with open(DATA, newline="", encoding="utf-8") as file:
    rows = list(csv.DictReader(file))

# Keep only reviews having both labels
rows = [
    row for row in rows
    if row["theme"].strip() and row["sentiment"].strip()
]

texts = [row["text"] for row in rows]
themes = [row["theme"] for row in rows]
sentiments = [row["sentiment"] for row in rows]

# Split data into training and testing sets
indices = list(range(len(rows)))

train_ids, test_ids = train_test_split(
    indices,
    test_size=0.25,
    random_state=42,
    stratify=themes
)

X_train = [texts[i] for i in train_ids]
X_test = [texts[i] for i in test_ids]

theme_train = [themes[i] for i in train_ids]
theme_test = [themes[i] for i in test_ids]

sentiment_train = [sentiments[i] for i in train_ids]
sentiment_test = [sentiments[i] for i in test_ids]

print("=" * 55)
print("       CUSTOMER COMPLAINT CLASSIFICATION")
print("=" * 55)

print("\nDATASET INFORMATION")
print("Total labelled reviews:", len(rows))
print("Training reviews:", len(train_ids))
print("Testing reviews:", len(test_ids))
print("Unlabelled reviews:", 1440 - len(rows))


# --------------------------------------------------
# 2. APPROACH 1: KEYWORD-BASED RULES
# --------------------------------------------------

print("\nRunning keyword-based classifier...")

start = time.perf_counter()

rule_results = classify(X_test)

rule_prediction_time = time.perf_counter() - start

rule_themes = [result["theme"] for result in rule_results]
rule_sentiments = [result["sentiment"] for result in rule_results]

rule_theme_accuracy = accuracy_score(
    theme_test, rule_themes
)

rule_sentiment_accuracy = accuracy_score(
    sentiment_test, rule_sentiments
)

rule_time_per_1000 = (
    rule_prediction_time / len(X_test)
) * 1000


# --------------------------------------------------
# 3. APPROACH 2: MULTINOMIAL NAIVE BAYES
# --------------------------------------------------

def make_model():
    return Pipeline([
        (
            "vectorizer",
            CountVectorizer(
                ngram_range=(1, 2),
                lowercase=True
            )
        ),
        (
            "classifier",
            MultinomialNB()
        )
    ])


theme_model = make_model()
sentiment_model = make_model()

print("\nTraining Naive Bayes models...")

training_start = time.perf_counter()

theme_model.fit(X_train, theme_train)
sentiment_model.fit(X_train, sentiment_train)

training_time = time.perf_counter() - training_start

print("Training completed.")

# Prediction time
prediction_start = time.perf_counter()

ml_themes = theme_model.predict(X_test)
ml_sentiments = sentiment_model.predict(X_test)

ml_prediction_time = time.perf_counter() - prediction_start

ml_theme_accuracy = accuracy_score(
    theme_test, ml_themes
)

ml_sentiment_accuracy = accuracy_score(
    sentiment_test, ml_sentiments
)

ml_time_per_1000 = (
    ml_prediction_time / len(X_test)
) * 1000


# --------------------------------------------------
# 4. DISPLAY RESULTS
# --------------------------------------------------

print("\n")
print("=" * 55)
print("                 MODEL COMPARISON")
print("=" * 55)

print("\nAPPROACH 1: KEYWORDS AND RULES")

print("Theme accuracy:",
      round(rule_theme_accuracy, 4))

print("Sentiment accuracy:",
      round(rule_sentiment_accuracy, 4))

print("Prediction time per 1000 reviews:",
      round(rule_time_per_1000, 4), "seconds")

print("Money cost: Rs. 0")


print("\nAPPROACH 2: MULTINOMIAL NAIVE BAYES")

print("Theme accuracy:",
      round(ml_theme_accuracy, 4))

print("Sentiment accuracy:",
      round(ml_sentiment_accuracy, 4))

print("Prediction time per 1000 reviews:",
      round(ml_time_per_1000, 4), "seconds")

print("Training time:",
      round(training_time, 4), "seconds")

print("Money cost: Rs. 0 (local execution)")


# --------------------------------------------------
# 5. FINAL COMPARISON
# --------------------------------------------------

print("\n")
print("=" * 55)
print("                  FINAL RESULT")
print("=" * 55)

if ml_theme_accuracy > rule_theme_accuracy:
    print("Better theme classification: Naive Bayes")
else:
    print("Better theme classification: Keywords and Rules")

if ml_sentiment_accuracy > rule_sentiment_accuracy:
    print("Better sentiment classification: Naive Bayes")
else:
    print("Better sentiment classification: Keywords and Rules")

print("\nRecommended approach: Multinomial Naive Bayes")
print("Reason: It learns patterns from labelled customer reviews.")

print("\n" + "=" * 55)
