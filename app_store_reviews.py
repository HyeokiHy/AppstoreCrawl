"""Fetch public Apple App Store reviews from Apple's RSS JSON feed."""

from __future__ import annotations

import time
from typing import Any

import requests


FEED_URL = (
    "https://itunes.apple.com/{country}/rss/customerreviews/"
    "page={page}/id={app_id}/sortby=mostrecent/json"
)
MAX_PAGES = 10


def _label(value: Any) -> str | None:
    if isinstance(value, dict):
        value = value.get("label")
    return None if value is None else str(value)


def _get_json(url: str, retries: int = 3, timeout: int = 15) -> dict[str, Any]:
    last_error: Exception | None = None
    for attempt in range(retries):
        try:
            response = requests.get(
                url, timeout=timeout, headers={"User-Agent": "AppstoreCrawl/1.0"}
            )
            response.raise_for_status()
            payload = response.json()
            if not isinstance(payload, dict):
                raise ValueError("응답이 JSON object가 아닙니다.")
            return payload
        except (requests.RequestException, ValueError) as exc:
            last_error = exc
            if attempt < retries - 1:
                time.sleep(2**attempt)
    raise RuntimeError(f"Apple 리뷰 요청 실패: {last_error}")


def _normalize(entry: dict[str, Any], app_id: str, country: str) -> dict[str, Any]:
    author = entry.get("author") or {}
    return {
        "store": "apple",
        "appId": app_id,
        "reviewId": _label(entry.get("id")),
        "author": _label(author.get("name")) if isinstance(author, dict) else None,
        "rating": _label(entry.get("im:rating")),
        "title": _label(entry.get("title")),
        "content": _label(entry.get("content")),
        "appVersion": _label(entry.get("im:version")),
        "createdAt": _label(entry.get("updated")),
        "country": country.lower(),
        "language": None,
    }


def collect_app_store_reviews(
    app_id: str, country: str = "kr", max_reviews: int | None = None
) -> list[dict[str, Any]]:
    reviews: list[dict[str, Any]] = []
    seen: set[str] = set()
    for page in range(1, MAX_PAGES + 1):
        url = FEED_URL.format(country=country.lower(), page=page, app_id=app_id)
        payload = _get_json(url)
        try:
            entries = payload["feed"].get("entry", [])
        except (KeyError, AttributeError) as exc:
            raise RuntimeError("예상하지 못한 Apple 리뷰 응답 형식입니다.") from exc
        if isinstance(entries, dict):
            entries = [entries]
        if not isinstance(entries, list):
            raise RuntimeError("예상하지 못한 Apple feed.entry 형식입니다.")
        page_items = [
            item for item in entries if isinstance(item, dict) and "im:rating" in item
        ]
        if not page_items:
            break
        for entry in page_items:
            review = _normalize(entry, app_id, country)
            review_id = review["reviewId"] or _fallback_key(review)
            if review_id in seen:
                continue
            seen.add(review_id)
            reviews.append(review)
            if max_reviews is not None and len(reviews) >= max_reviews:
                return reviews
        print(f"Apple page {page}: 현재 {len(reviews)}개")
    return reviews


def _fallback_key(review: dict[str, Any]) -> str:
    return "|".join(
        str(review.get(field) or "")
        for field in ("author", "rating", "content", "createdAt")
    )
