"""Groq API를 활용한 경쟁사 식별 및 리스트업"""

from __future__ import annotations

import json
import time
import requests
from config import GROQ_API_KEY, GROQ_MODEL

GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"


def _call_llm(system_prompt: str, user_prompt: str) -> str:
    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json",
    }
    body = {
        "model": GROQ_MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": 0.7,
        "max_tokens": 4096,
    }
    for attempt in range(3):
        try:
            resp = requests.post(GROQ_API_URL, headers=headers, json=body, timeout=60)
            if resp.status_code == 429 and attempt < 2:
                time.sleep(10 * (attempt + 1))
                continue
            resp.raise_for_status()
            return resp.json()["choices"][0]["message"]["content"]
        except requests.RequestException as e:
            if attempt < 2:
                time.sleep(10 * (attempt + 1))
                continue
            raise


def find_competitors(category: str, market_data: dict, collected_articles: list[dict]) -> list[dict]:
    """
    수집된 시장 데이터를 기반으로 경쟁사 10개 리스트업
    """
    system = """당신은 브랜드 컨설팅을 위한 경쟁사 분석 전문가입니다.
주어진 시장 카테고리와 수집된 데이터를 바탕으로, 해당 시장에서 가장 중요한 경쟁사 브랜드를 식별합니다.
매출 규모, 브랜드 인지도, 시장 점유율, 업계 영향력을 종합적으로 고려합니다.
반드시 JSON 형식으로만 응답하세요."""

    article_titles = "\n".join([
        f"- {a['title']}" for a in collected_articles[:40]
    ]) if collected_articles else "(수집된 기사 없음)"

    market_overview = market_data.get("market_overview", "")
    key_trends = ", ".join(market_data.get("key_trends", []))

    prompt = f"""다음 시장에서 주요 경쟁사 브랜드 10개를 리스트업해주세요.

시장 카테고리: {category}

시장 개요:
{market_overview}

주요 트렌드: {key_trends}

관련 기사 제목들 (브랜드 참고용):
{article_titles}

다음 JSON 형식으로 경쟁사 10개를 리스트업해주세요. 매출 규모와 인지도가 높은 순서대로 정렬하세요:
[
    {{
        "rank": 1,
        "name": "브랜드명",
        "name_en": "Brand Name (영문명)",
        "website": "https://www.example.com",
        "description": "브랜드 소개 (1~2문장)",
        "market_position": "시장 내 포지션 (리더/챌린저/니치 등)",
        "estimated_scale": "매출 규모 추정 (대/중/소)",
        "key_strength": "핵심 강점"
    }},
    ...
]"""

    result = _call_llm(system, prompt)

    try:
        if "```json" in result:
            result = result.split("```json")[1].split("```")[0]
        elif "```" in result:
            result = result.split("```")[1].split("```")[0]
        competitors = json.loads(result.strip())
        if isinstance(competitors, list):
            return competitors[:10]
        return []
    except (json.JSONDecodeError, IndexError):
        return []
