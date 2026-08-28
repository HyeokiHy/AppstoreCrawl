# AppstoreCrawl

Apple App Store와 Google Play의 공개 앱 리뷰를 공통 컬럼으로 정리해 CSV로 저장하는 작은 Python CLI 도구입니다.

## 수집 방식

- **Apple App Store**: 인증이 필요한 App Store Connect API 대신, 공개 앱을 조회할 수 있는 Apple customer reviews RSS JSON feed를 사용합니다. 국가별 최대 10페이지, 약 500개의 최근 리뷰를 가져올 수 있습니다.
- **Google Play**: 공식 Developer API는 자신의 앱과 인증이 필요하므로, 공개 앱 조회를 위해 MIT 라이선스의 `google-play-scraper` Python 라이브러리를 사용합니다. continuation token으로 페이지를 순회합니다.

HTML scraping이나 Playwright/Selenium은 사용하지 않습니다. 두 공개 수집 방식은 Store 응답 변경의 영향을 받을 수 있습니다.

## 설치

Python 3.10 이상을 권장합니다.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 실행

Apple App Store:

```bash
python main.py --store apple --app-id 389801252 --country kr --max-reviews 100
```

Google Play:

```bash
python main.py \
  --store google \
  --app-id com.spotify.music \
  --country kr \
  --language ko \
  --max-reviews 100
```

기본 출력 경로:

```text
output/apple_389801252_reviews.csv
output/google_com.spotify.music_reviews.csv
```

다른 경로는 `--output result.csv`로 지정합니다. CSV는 Excel에서 한국어가 깨지지 않도록 UTF-8 BOM(`utf-8-sig`)으로 저장됩니다.

공통 컬럼:

```text
store, appId, reviewId, author, rating, title, content,
appVersion, createdAt, country, language
```

스토어에서 제공하지 않는 값은 빈 칸입니다. Apple의 `language`와 Google의 `title`이 대표적입니다.

## 제한사항

- Apple RSS는 국가별 최근 리뷰 약 500개까지만 제공합니다.
- Google Play 전체 리뷰 수가 매우 큰 앱에서 `--max-reviews`를 생략하면 오래 걸릴 수 있으므로 제한값 사용을 권장합니다.
- `country`와 `language`는 조회 조건이며 작성자의 실제 거주 국가나 실제 작성 언어를 보장하지 않습니다.
