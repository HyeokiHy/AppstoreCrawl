"""Write normalized reviews to an Excel-friendly UTF-8 CSV file."""

import csv
from pathlib import Path
from typing import Any


COLUMNS = [
    "store", "appId", "reviewId", "author", "rating", "title", "content",
    "appVersion", "createdAt", "country", "language",
]


def export_reviews(reviews: list[dict[str, Any]], output: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=COLUMNS, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(reviews)
