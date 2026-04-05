"""경쟁사 웹사이트에서 브랜드 버벌 정보 스크래핑"""

from __future__ import annotations

import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin


ABOUT_PAGE_PATHS = [
    "/about", "/about-us", "/brand", "/brand-story",
    "/story", "/company", "/about/brand",
    "/ko/about", "/kr/about", "/pages/about",
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}


def _extract_text(soup: BeautifulSoup) -> str:
    """페이지에서 의미있는 텍스트 추출"""
    for tag in soup(["script", "style", "nav", "footer", "header", "noscript"]):
        tag.decompose()

    text = soup.get_text(separator="\n", strip=True)
    lines = [line.strip() for line in text.splitlines() if len(line.strip()) > 10]
    return "\n".join(lines[:200])


def _extract_meta(soup: BeautifulSoup) -> dict:
    """메타 태그에서 브랜드 관련 정보 추출"""
    meta = {}
    for tag in soup.find_all("meta"):
        name = tag.get("name", "") or tag.get("property", "")
        content = tag.get("content", "")
        if name.lower() in ("description", "og:description", "og:title", "og:site_name"):
            meta[name.lower()] = content
    return meta


def scrape_brand_page(url: str) -> dict:
    """
    브랜드 웹사이트의 메인 + About 페이지에서 버벌 정보 수집

    Args:
        url: 브랜드 공식 웹사이트 URL

    Returns:
        수집된 브랜드 버벌 정보
    """
    result = {
        "url": url,
        "main_page": {"meta": {}, "text": ""},
        "about_page": {"url": "", "text": ""},
    }

    # 메인 페이지 수집
    try:
        resp = requests.get(url, headers=HEADERS, timeout=10, allow_redirects=True)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")
        result["main_page"]["meta"] = _extract_meta(soup)
        result["main_page"]["text"] = _extract_text(soup)[:3000]
    except requests.RequestException:
        return result

    # About 페이지 탐색
    for path in ABOUT_PAGE_PATHS:
        about_url = urljoin(url, path)
        try:
            resp = requests.get(about_url, headers=HEADERS, timeout=10, allow_redirects=True)
            if resp.status_code == 200:
                soup = BeautifulSoup(resp.text, "html.parser")
                about_text = _extract_text(soup)
                if len(about_text) > 100:
                    result["about_page"]["url"] = about_url
                    result["about_page"]["text"] = about_text[:5000]
                    break
        except requests.RequestException:
            continue

    return result


def scrape_competitors(competitors: list[dict]) -> list[dict]:
    """
    경쟁사 리스트의 웹사이트에서 버벌 정보 일괄 수집

    Args:
        competitors: [{"name": "브랜드명", "website": "URL"}, ...]

    Returns:
        각 경쟁사의 버벌 수집 결과 리스트
    """
    results = []
    for comp in competitors:
        website = comp.get("website", "")
        if not website:
            results.append({"name": comp.get("name", ""), "data": None})
            continue

        if not website.startswith("http"):
            website = "https://" + website

        data = scrape_brand_page(website)
        results.append({
            "name": comp.get("name", ""),
            "data": data,
        })

    return results
