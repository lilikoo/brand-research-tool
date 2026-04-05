"""네이버 데이터랩 API를 통한 검색 트렌드 데이터 수집"""

from __future__ import annotations

import requests
from datetime import datetime, timedelta
from config import NAVER_CLIENT_ID, NAVER_CLIENT_SECRET


def get_search_trend(
    keywords: list[str],
    start_date: str | None = None,
    end_date: str | None = None,
    time_unit: str = "month",
) -> dict:
    """
    네이버 데이터랩 검색어 트렌드 조회

    Args:
        keywords: 검색어 리스트 (최대 5개)
        start_date: 시작일 (YYYY-MM-DD), 기본 1년 전
        end_date: 종료일 (YYYY-MM-DD), 기본 오늘
        time_unit: 시간 단위 ("date", "week", "month")

    Returns:
        트렌드 데이터 딕셔너리
    """
    if not NAVER_CLIENT_ID or not NAVER_CLIENT_SECRET:
        return {"keywords": keywords, "data": [], "error": "API 키가 설정되지 않았습니다."}

    if not end_date:
        end_date = datetime.now().strftime("%Y-%m-%d")
    if not start_date:
        start_date = (datetime.now() - timedelta(days=365)).strftime("%Y-%m-%d")

    url = "https://openapi.naver.com/v1/datalab/search"
    headers = {
        "X-Naver-Client-Id": NAVER_CLIENT_ID,
        "X-Naver-Client-Secret": NAVER_CLIENT_SECRET,
        "Content-Type": "application/json",
    }

    keyword_groups = []
    for kw in keywords[:5]:
        keyword_groups.append({
            "groupName": kw,
            "keywords": [kw],
        })

    body = {
        "startDate": start_date,
        "endDate": end_date,
        "timeUnit": time_unit,
        "keywordGroups": keyword_groups,
    }

    try:
        resp = requests.post(url, headers=headers, json=body, timeout=10)
        resp.raise_for_status()
        data = resp.json()

        results = {}
        for group in data.get("results", []):
            name = group.get("title", "")
            periods = []
            for item in group.get("data", []):
                periods.append({
                    "period": item.get("period", ""),
                    "ratio": item.get("ratio", 0),
                })
            results[name] = periods

        return {"keywords": keywords, "data": results}

    except requests.RequestException:
        return {"keywords": keywords, "data": [], "error": "API 호출 실패"}
