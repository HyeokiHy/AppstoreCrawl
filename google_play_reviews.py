"""Fetch public Google Play reviews with google-play-scraper."""

from __future__ import annotations

import time
from typing import Any

from google_play_scraper import Sort, reviews as fetch_reviews


PAGE_SIZE = 200


def _fetch_page(
    package_name: str,
    country: str,
    language: str,
    continuation_token: Any,
    retries: int = 3,
) -> tuple[list[dict[str, Any]], Any]:
    last_error: Exception | None = None
    for attempt in range(retries):
        try:
            return fetch_reviews(
                package_name,
                lang=language,
                country=country,
                sort=Sort.NEWEST,
                count=PAGE_SIZE,
                continuation_token=continuation_token,
            )
        except Exception as exc:
            last_error = exc
            if attempt < retries - 1:
                time.sleep(2**attempt)
    raise RuntimeError(f"Google Play 리뷰 요청 실패: {last_error}")


def _iso(value: Any) -> str | None:
    if value is None:
        return None
    return value.isoformat() if hasattr(value, "isoformat") else str(value)


def _normalize(
    item: dict[str, Any], package_name: str, country: str, language: str
) -> dict[str, Any]:
    return {
        "store": "google",
        "appId": package_name,
        "reviewId": item.get("reviewId"),
        "author": item.get("userName"),
        "rating": item.get("score"),
        "title": None,
        "content": item.get("content"),
        "appVersion": item.get("reviewCreatedVersion") or item.get("appVersion"),
        "createdAt": _iso(item.get("at")),
        "country": country.lower(),
        "language": language.lower(),
    }


def collect_google_play_reviews(
    package_name: str,
    country: str = "kr",
    language: str = "ko",
    max_reviews: int | None = None,
) -> list[dict[str, Any]]:
    collected: list[dict[str, Any]] = []
    seen_reviews: set[str] = set()
    seen_tokens: set[str] = set()
    token: Any = None
    page = 1
    while True:
        items, next_token = _fetch_page(package_name, country.lower(), language.lower(), token)
        if not isinstance(items, list):
            raise RuntimeError("예상하지 못한 Google Play 리뷰 응답 형식입니다.")
        if not items:
            break
        for item in items:
            if not isinstance(item, dict):
                raise RuntimeError("예상하지 못한 Google Play 리뷰 항목입니다.")
            review = _normalize(item, package_name, country, language)
            review_id = review["reviewId"] or _fallback_key(review)
            if review_id in seen_reviews:
                continue
            seen_reviews.add(review_id)
            collected.append(review)
            if max_reviews is not None and len(collected) >= max_reviews:
                return collected
        print(f"Google page {page}: 현재 {len(collected)}개")
        if next_token is None:
            break
        token_key = repr(next_token)
        if token_key in seen_tokens:
            raise RuntimeError("Google Play pagination token이 반복되었습니다.")
        seen_tokens.add(token_key)
        token = next_token
        page += 1
        time.sleep(0.2)
    return collected


def _fallback_key(review: dict[str, Any]) -> str:
    return "|".join(
        str(review.get(field) or "")
        for field in ("author", "rating", "content", "createdAt")
    )
