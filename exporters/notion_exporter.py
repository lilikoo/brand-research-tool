"""노션 페이지 자동 생성 모듈"""

from __future__ import annotations

from notion_client import Client
from config import NOTION_TOKEN, NOTION_DATABASE_ID


def _get_client() -> Client | None:
    if not NOTION_TOKEN:
        return None
    return Client(auth=NOTION_TOKEN)


def _text_block(text: str) -> dict:
    """텍스트 블록 생성"""
    return {
        "object": "block",
        "type": "paragraph",
        "paragraph": {
            "rich_text": [{"type": "text", "text": {"content": text[:2000]}}]
        },
    }


def _heading2(text: str) -> dict:
    return {
        "object": "block",
        "type": "heading_2",
        "heading_2": {
            "rich_text": [{"type": "text", "text": {"content": text}}]
        },
    }


def _heading3(text: str) -> dict:
    return {
        "object": "block",
        "type": "heading_3",
        "heading_3": {
            "rich_text": [{"type": "text", "text": {"content": text}}]
        },
    }


def _bullet(text: str) -> dict:
    return {
        "object": "block",
        "type": "bulleted_list_item",
        "bulleted_list_item": {
            "rich_text": [{"type": "text", "text": {"content": text[:2000]}}]
        },
    }


def _divider() -> dict:
    return {"object": "block", "type": "divider", "divider": {}}


def export_to_notion(
    category: str,
    market_analysis: dict,
    competitors: list[dict],
    brand_verbals: list[dict],
    comparison: dict,
) -> str | None:
    """
    리서치 결과를 노션 페이지로 생성

    Returns:
        생성된 노션 페이지 URL, 실패 시 None
    """
    client = _get_client()
    if not client or not NOTION_DATABASE_ID:
        return None

    blocks = []

    # 1. 시장 개요
    blocks.append(_heading2("1. 시장 개요"))
    blocks.append(_text_block(market_analysis.get("market_overview", "")))

    blocks.append(_heading3("주요 트렌드"))
    for trend in market_analysis.get("key_trends", []):
        blocks.append(_bullet(trend))

    blocks.append(_heading3("소비자 인사이트"))
    for insight in market_analysis.get("consumer_insights", []):
        blocks.append(_bullet(insight))

    blocks.append(_divider())

    # 2. 경쟁사 리스트
    blocks.append(_heading2("2. 경쟁사 리스트 (Top 10)"))
    for comp in competitors:
        rank = comp.get("rank", "")
        name = comp.get("name", "")
        position = comp.get("market_position", "")
        strength = comp.get("key_strength", "")
        blocks.append(_bullet(f"{rank}. {name} | {position} | {strength}"))

    blocks.append(_divider())

    # 3. 경쟁사 버벌 분석
    blocks.append(_heading2("3. 경쟁사 버벌 분석"))
    for bv in brand_verbals:
        verbal = bv.get("verbal", {})
        blocks.append(_heading3(bv.get("name", "")))
        blocks.append(_bullet(f"브랜드 정의: {verbal.get('brand_definition', 'N/A')}"))
        blocks.append(_bullet(f"태그라인: {verbal.get('tagline', 'N/A')}"))
        blocks.append(_bullet(f"브랜드 스토리: {verbal.get('brand_story', 'N/A')}"))
        blocks.append(_bullet(f"톤앤매너: {verbal.get('tone_of_voice', 'N/A')}"))

        words = verbal.get("frequently_used_words", [])
        if words:
            blocks.append(_bullet(f"자주 사용하는 단어: {', '.join(words)}"))

    blocks.append(_divider())

    # 4. 비교 분석
    blocks.append(_heading2("4. 버벌 비교 분석"))

    common = comparison.get("common_keywords", [])
    if common:
        blocks.append(_heading3("공통 키워드"))
        blocks.append(_text_block(", ".join(common)))

    blocks.append(_heading3("브랜드별 차별화 키워드"))
    for brand, keywords in comparison.get("differentiating_keywords", {}).items():
        blocks.append(_bullet(f"{brand}: {', '.join(keywords)}"))

    blocks.append(_heading3("핵심 인사이트"))
    for insight in comparison.get("key_insights", []):
        blocks.append(_bullet(insight))

    whitespace = comparison.get("verbal_whitespace", "")
    if whitespace:
        blocks.append(_heading3("버벌 화이트스페이스"))
        blocks.append(_text_block(whitespace))

    # 노션은 한 번에 최대 100블록
    blocks = blocks[:100]

    try:
        page = client.pages.create(
            parent={"database_id": NOTION_DATABASE_ID},
            properties={
                "title": {
                    "title": [
                        {"text": {"content": f"[리서치] {category}"}}
                    ]
                }
            },
            children=blocks,
        )
        return page.get("url", "")
    except Exception as e:
        return None
