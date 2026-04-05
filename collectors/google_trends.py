"""Google Trends 데이터 수집 (pytrends)"""

from __future__ import annotations

from pytrends.request import TrendReq


def get_google_trends(keywords: list[str], timeframe: str = "today 12-m", geo: str = "") -> dict:
    """
    Google Trends 데이터 수집

    Args:
        keywords: 검색어 리스트 (최대 5개)
        timeframe: 기간 ("today 12-m", "today 3-m" 등)
        geo: 국가 코드 ("KR", "US", "" = 전세계)

    Returns:
        트렌드 데이터 딕셔너리
    """
    try:
        pytrends = TrendReq(hl="ko", tz=540)
        pytrends.build_payload(keywords[:5], timeframe=timeframe, geo=geo)

        # 시간별 관심도
        interest_over_time = pytrends.interest_over_time()
        time_data = {}
        if not interest_over_time.empty:
            for kw in keywords[:5]:
                if kw in interest_over_time.columns:
                    time_data[kw] = [
                        {"date": str(date.date()), "value": int(val)}
                        for date, val in interest_over_time[kw].items()
                    ]

        # 관련 검색어
        related_queries = pytrends.related_queries()
        related = {}
        for kw in keywords[:5]:
            if kw in related_queries:
                top = related_queries[kw].get("top")
                rising = related_queries[kw].get("rising")
                related[kw] = {
                    "top": top.to_dict("records") if top is not None and not top.empty else [],
                    "rising": rising.to_dict("records") if rising is not None and not rising.empty else [],
                }

        return {
            "keywords": keywords,
            "geo": geo or "worldwide",
            "interest_over_time": time_data,
            "related_queries": related,
        }

    except Exception:
        return {
            "keywords": keywords,
            "geo": geo or "worldwide",
            "interest_over_time": {},
            "related_queries": {},
            "error": "Google Trends 데이터 수집 실패",
        }


def collect_trends_data(keywords_kr: list[str], keywords_en: list[str]) -> dict:
    """한국 + 글로벌 트렌드 데이터 통합 수집"""
    kr_trends = get_google_trends(keywords_kr, geo="KR")
    global_trends = get_google_trends(keywords_en, geo="")

    return {
        "korea": kr_trends,
        "global": global_trends,
    }
