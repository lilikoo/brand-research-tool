"""네이버 검색 API를 통한 뉴스/블로그 데이터 수집"""

from __future__ import annotations

import requests
import re
from config import NAVER_CLIENT_ID, NAVER_CLIENT_SECRET


def _clean_html(text: str) -> str:
    """HTML 태그 및 특수문자 제거"""
    text = re.sub(r"<[^>]+>", "", text)
    text = text.replace("&quot;", '"').replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
    return text.strip()


def search_naver(query: str, category: str = "news", display: int = 20) -> list[dict]:
    """
    네이버 검색 API 호출

    Args:
        query: 검색어
        category: 검색 카테고리 ("news" 또는 "blog")
        display: 결과 수 (최대 100)

    Returns:
        검색 결과 리스트
    """
    if not NAVER_CLIENT_ID or not NAVER_CLIENT_SECRET:
        return []

    url = f"https://openapi.naver.com/v1/search/{category}.json"
    headers = {
        "X-Naver-Client-Id": NAVER_CLIENT_ID,
        "X-Naver-Client-Secret": NAVER_CLIENT_SECRET,
    }
    params = {
        "query": query,
        "display": min(display, 100),
        "sort": "date",
    }

    try:
        resp = requests.get(url, headers=headers, params=params, timeout=10)
        resp.raise_for_status()
        data = resp.json()

        results = []
        for item in data.get("items", []):
            results.append({
                "title": _clean_html(item.get("title", "")),
                "description": _clean_html(item.get("description", "")),
                "link": item.get("link", ""),
                "date": item.get("pubDate", ""),
                "source": category,
            })
        return results

    except requests.RequestException:
        return []


def collect_naver_news(queries: list[str], count_per_query: int = 20) -> list[dict]:
    """여러 쿼리로 네이버 뉴스 수집"""
    all_results = []
    for query in queries:
        results = search_naver(query, category="news", display=count_per_query)
        all_results.extend(results)
    return all_results


def collect_naver_blogs(queries: list[str], count_per_query: int = 10) -> list[dict]:
    """여러 쿼리로 네이버 블로그 수집"""
    all_results = []
    for query in queries:
        results = search_naver(query, category="blog", display=count_per_query)
        all_results.extend(results)
    return all_results
