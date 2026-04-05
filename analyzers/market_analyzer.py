"""Groq API를 활용한 시장 분석 모듈"""

from __future__ import annotations

import json
import time
import requests
from config import GROQ_API_KEY, GROQ_MODEL

GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"


def _call_llm(system_prompt: str, user_prompt: str) -> str:
    """Groq API 호출 공통 함수 (재시도 포함)"""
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


def generate_search_queries(category: str, context: str = "") -> dict:
    """
    시장 카테고리를 입력받아 검색 쿼리 세트를 생성

    Returns:
        {"korean": [...], "english": [...], "trend_keywords_kr": [...], "trend_keywords_en": [...]}
    """
    system = "당신은 시장 리서치 전문가입니다. 주어진 시장 카테고리에 대해 효과적인 검색 쿼리를 생성합니다. 반드시 JSON 형식으로만 응답하세요."

    prompt = f"""다음 시장 카테고리에 대한 리서치를 위한 검색 쿼리를 생성해주세요.

시장 카테고리: {category}
{f'추가 컨텍스트: {context}' if context else ''}

다음 JSON 형식으로 응답해주세요:
{{
    "korean": ["한국어 검색 쿼리 5~8개 - 시장 동향, 소비자 트렌드, 주요 브랜드 관련"],
    "english": ["영어 검색 쿼리 5~8개 - 같은 주제의 글로벌 관점"],
    "trend_keywords_kr": ["한국어 트렌드 키워드 3~5개 - 네이버/구글 트렌드 조회용"],
    "trend_keywords_en": ["영어 트렌드 키워드 3~5개 - 글로벌 트렌드 조회용"]
}}"""

    result = _call_llm(system, prompt)

    try:
        if "```json" in result:
            result = result.split("```json")[1].split("```")[0]
        elif "```" in result:
            result = result.split("```")[1].split("```")[0]
        return json.loads(result.strip())
    except (json.JSONDecodeError, IndexError):
        return {
            "korean": [f"{category} 시장 동향", f"{category} 트렌드", f"{category} 소비자"],
            "english": [f"{category} market trend", f"{category} industry"],
            "trend_keywords_kr": [category],
            "trend_keywords_en": [category],
        }


def analyze_market(category: str, collected_data: dict) -> dict:
    """
    수집된 데이터를 기반으로 시장 분석 인사이트 생성
    """
    system = "당신은 브랜드 컨설팅을 위한 시장 리서치 전문가입니다. 수집된 데이터를 분석하여 브랜드 전략에 유용한 시장 인사이트를 도출합니다. 반드시 JSON 형식으로만 응답하세요."

    news_summary = ""
    if collected_data.get("naver_news"):
        articles = collected_data["naver_news"][:30]
        news_summary = "\n".join([f"- {a['title']}: {a['description'][:100]}" for a in articles])

    blog_summary = ""
    if collected_data.get("naver_blogs"):
        blogs = collected_data["naver_blogs"][:20]
        blog_summary = "\n".join([f"- {b['title']}: {b['description'][:100]}" for b in blogs])

    google_summary = ""
    if collected_data.get("google_results"):
        items = collected_data["google_results"][:20]
        google_summary = "\n".join([f"- {r['title']}: {r['description'][:100]}" for r in items])

    trends_summary = json.dumps(collected_data.get("trends", {}), ensure_ascii=False, default=str)[:3000]

    prompt = f"""다음은 "{category}" 시장에 대해 수집한 데이터입니다. 이를 분석하여 시장 인사이트를 생성해주세요.

## 한국 뉴스 기사
{news_summary or '(수집된 데이터 없음)'}

## 한국 블로그/콘텐츠
{blog_summary or '(수집된 데이터 없음)'}

## 글로벌 검색 결과
{google_summary or '(수집된 데이터 없음)'}

## 검색 트렌드 데이터
{trends_summary}

다음 JSON 형식으로 시장 분석 결과를 작성해주세요:
{{
    "market_overview": "시장 개요 (3~5문장)",
    "market_size_and_growth": "시장 규모 및 성장 추이 (데이터에서 추론 가능한 내용)",
    "key_trends": ["주요 트렌드 1", "주요 트렌드 2", "주요 트렌드 3", "..."],
    "consumer_insights": ["소비자 인사이트 1", "소비자 인사이트 2", "..."],
    "key_keywords": ["시장을 정의하는 핵심 키워드들"],
    "opportunities": ["브랜드 관점의 기회 요인들"],
    "threats": ["브랜드 관점의 위협 요인들"]
}}"""

    result = _call_llm(system, prompt)

    try:
        if "```json" in result:
            result = result.split("```json")[1].split("```")[0]
        elif "```" in result:
            result = result.split("```")[1].split("```")[0]
        return json.loads(result.strip())
    except (json.JSONDecodeError, IndexError):
        return {"market_overview": result, "key_trends": [], "consumer_insights": [], "key_keywords": []}
