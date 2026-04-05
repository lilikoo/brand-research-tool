"""SerpAPI를 통한 Google 검색 데이터 수집"""

from __future__ import annotations

import requests
from config import SERPAPI_KEY


def search_google(query: str, num: int = 10, gl: str = "us", hl: str = "en") -> list[dict]:
    """
    SerpAPI를 통한 Google 검색

    Args:
        query: 검색어
        num: 결과 수
        gl: 국가 코드 ("us", "kr")
        hl: 언어 코드 ("en", "ko")

    Returns:
        검색 결과 리스트
    """
    if not SERPAPI_KEY:
        return []

    url = "https://serpapi.com/search.json"
    params = {
        "q": query,
        "num": num,
        "gl": gl,
        "hl": hl,
        "api_key": SERPAPI_KEY,
    }

    try:
        resp = requests.get(url, params=params, timeout=15)
        resp.raise_for_status()
        data = resp.json()

        results = []
        for item in data.get("organic_results", []):
            results.append({
                "title": item.get("title", ""),
                "description": item.get("snippet", ""),
                "link": item.get("link", ""),
                "source": "google",
            })
        return results

    except requests.RequestException:
        return []


def search_google_news(query: str, num: int = 10, gl: str = "us", hl: str = "en") -> list[dict]:
    """SerpAPI를 통한 Google News 검색"""
    if not SERPAPI_KEY:
        return []

    url = "https://serpapi.com/search.json"
    params = {
        "q": query,
        "tbm": "nws",
        "num": num,
        "gl": gl,
        "hl": hl,
        "api_key": SERPAPI_KEY,
    }

    try:
        resp = requests.get(url, params=params, timeout=15)
        resp.raise_for_status()
        data = resp.json()

        results = []
        for item in data.get("news_results", []):
            results.append({
                "title": item.get("title", ""),
                "description": item.get("snippet", ""),
                "link": item.get("link", ""),
                "date": item.get("date", ""),
                "source": "google_news",
            })
        return results

    except requests.RequestException:
        return []


def collect_google_data(queries_en: list[str], queries_kr: list[str]) -> dict:
    """영어/한국어 쿼리로 Google 데이터 통합 수집"""
    all_results = []

    for query in queries_en:
        all_results.extend(search_google(query, gl="us", hl="en"))
        all_results.extend(search_google_news(query, gl="us", hl="en"))

    for query in queries_kr:
        all_results.extend(search_google(query, gl="kr", hl="ko"))
        all_results.extend(search_google_news(query, gl="kr", hl="ko"))

    return {
        "results": all_results,
        "total": len(all_results),
    }
