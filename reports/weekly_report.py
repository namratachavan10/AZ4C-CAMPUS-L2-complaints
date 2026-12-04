
import csv
import sys
from pathlib import Path

# Get the main project folder
ROOT = Path(__file__).resolve().parents[1]

# Add the main project folder to Python's import path
sys.path.insert(0, str(ROOT))

from reviews import weekly_report

# Dataset location
DATA = ROOT / "data" / "reviews.csv"


def main():
    # Load all reviews
    with open(DATA, newline="", encoding="utf-8") as file:
        reviews = list(csv.DictReader(file))

    if not reviews:
        print("No reviews found in the dataset.")
        return

    # Find all available weeks
    dates = sorted(set(row["date"] for row in reviews))

    # Group dates into consecutive 7-day periods
    from datetime import date, timedelta

    first_date = min(date.fromisoformat(d) for d in dates)
    last_date = max(date.fromisoformat(d) for d in dates)

    week_start = first_date

    print("=" * 65)
    print("       TIFFINROCKET - WEEKLY CUSTOMER COMPLAINT REPORT")
    print("=" * 65)

    while week_start <= last_date:
        start = week_start.isoformat()

        report = weekly_report(reviews, start)

        print(f"\nWEEK STARTING: {start}")
        print("-" * 65)

        if not report:
            print("No negative complaints found this week.")
        else:
            for index, item in enumerate(report, start=1):
                print(f"\n{index}. Theme: {item['theme']}")
                print(f"   Complaints: {item['count']}")
                print(f"   Example: {item['example']}")

        week_start += timedelta(days=7)

    print("\n" + "=" * 65)
    print("             WEEKLY REPORT COMPLETED")
    print("=" * 65)


if __name__ == "__main__":
    main()
