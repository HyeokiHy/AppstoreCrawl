#!/usr/bin/env python3
"""Command line entry point for App Store and Google Play review exports."""

import argparse
import sys
from pathlib import Path

from app_store_reviews import collect_app_store_reviews
from google_play_reviews import collect_google_play_reviews
from review_exporter import export_reviews


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Apple App Store 또는 Google Play 리뷰를 CSV로 저장합니다."
    )
    parser.add_argument("--store", required=True, choices=("apple", "google"))
    parser.add_argument("--app-id", required=True, help="Apple appId 또는 Google packageName")
    parser.add_argument("--country", default="kr", help="스토어 국가 코드 (기본값: kr)")
    parser.add_argument("--language", help="Google 리뷰 언어 코드 (예: ko)")
    parser.add_argument("--max-reviews", type=int, help="수집할 최대 리뷰 수")
    parser.add_argument("--output", type=Path, help="출력 CSV 경로")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if args.max_reviews is not None and args.max_reviews < 1:
        print("오류: --max-reviews는 1 이상이어야 합니다.", file=sys.stderr)
        return 2

    output = args.output or Path("output") / f"{args.store}_{args.app_id}_reviews.csv"
    try:
        print(f"수집 시작: store={args.store}, app={args.app_id}")
        if args.store == "apple":
            reviews = collect_app_store_reviews(args.app_id, args.country, args.max_reviews)
        else:
            reviews = collect_google_play_reviews(
                args.app_id, args.country, args.language or "en", args.max_reviews
            )
        export_reviews(reviews, output)
        if not reviews:
            print(f"리뷰가 없습니다. 빈 CSV를 생성했습니다: {output}")
        else:
            print(f"완료: {len(reviews)}개 리뷰를 저장했습니다: {output}")
        return 0
    except Exception as exc:
        print(
            f"오류: store={args.store}, app={args.app_id} 수집 실패: {exc}",
            file=sys.stderr,
        )
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
