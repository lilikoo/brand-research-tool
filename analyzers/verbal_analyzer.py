"""Groq API를 활용한 경쟁사 브랜드 버벌 분석"""

from __future__ import annotations

import json
import time
import requests
from config import GROQ_API_KEY, GROQ_MODEL

GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"


def _call_llm(system_prompt: str, user_prompt: str, max_tokens: int = 4096) -> str:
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
        "max_tokens": max_tokens,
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


def analyze_single_brand_verbal(brand_name: str, scraped_data: dict) -> dict:
    """단일 브랜드의 버벌 요소 분석"""
    system = """당신은 브랜드 버벌 전략 전문가입니다.
브랜드의 웹사이트 텍스트를 분석하여 브랜드 정의, 태그라인, 스토리, 주요 메시지를 추출합니다.
반드시 JSON 형식으로만 응답하세요."""

    main_text = ""
    about_text = ""
    meta_info = {}

    if scraped_data and scraped_data.get("data"):
        data = scraped_data["data"]
        main_text = data.get("main_page", {}).get("text", "")[:2000]
        about_text = data.get("about_page", {}).get("text", "")[:3000]
        meta_info = data.get("main_page", {}).get("meta", {})

    if not main_text and not about_text:
        prompt = f""""{brand_name}" 브랜드에 대해 알고 있는 정보를 바탕으로 버벌 요소를 분석해주세요.

다음 JSON 형식으로 응답해주세요:
{{
    "brand_definition": "브랜드가 스스로를 어떻게 정의하는지 (1~2문장)",
    "tagline": "공식 태그라인/슬로건 (알려진 경우)",
    "brand_story": "브랜드 스토리 요약 (2~3문장)",
    "key_messages": ["핵심 메시지 1", "핵심 메시지 2", "..."],
    "tone_of_voice": "브랜드 톤앤매너 설명",
    "frequently_used_words": ["자주 사용하는 단어/표현들"],
    "verbal_characteristics": "버벌 특징 요약 (2~3문장)"
}}"""
    else:
        meta_str = json.dumps(meta_info, ensure_ascii=False) if meta_info else "(없음)"

        prompt = f"""다음은 "{brand_name}" 브랜드 웹사이트에서 수집한 텍스트입니다. 이를 분석하여 브랜드 버벌 요소를 추출해주세요.

## 메타 정보
{meta_str}

## 메인 페이지 텍스트
{main_text or '(수집 실패)'}

## About/브랜드 소개 페이지 텍스트
{about_text or '(수집 실패)'}

다음 JSON 형식으로 응답해주세요:
{{
    "brand_definition": "브랜드가 스스로를 어떻게 정의하는지 (웹사이트 텍스트 기반, 1~2문장)",
    "tagline": "공식 태그라인/슬로건 (텍스트에서 추출)",
    "brand_story": "브랜드 스토리 요약 (2~3문장)",
    "key_messages": ["핵심 메시지 1", "핵심 메시지 2", "..."],
    "tone_of_voice": "브랜드 톤앤매너 설명",
    "frequently_used_words": ["자주 사용하는 단어/표현들"],
    "verbal_characteristics": "버벌 특징 요약 (2~3문장)"
}}"""

    result = _call_llm(system, prompt)

    try:
        if "```json" in result:
            result = result.split("```json")[1].split("```")[0]
        elif "```" in result:
            result = result.split("```")[1].split("```")[0]
        return json.loads(result.strip())
    except (json.JSONDecodeError, IndexError):
        return {"brand_definition": result, "tagline": "", "brand_story": "", "key_messages": []}


def analyze_verbal_comparison(category: str, brand_verbals: list[dict]) -> dict:
    """경쟁사 간 버벌 비교 분석 (키워드 차별화 포인트 추출)"""
    system = """당신은 브랜드 버벌 전략 분석 전문가입니다.
여러 경쟁 브랜드의 버벌 요소를 비교 분석하여, 공통적으로 사용되는 키워드와 각 브랜드만의 차별화된 키워드를 추출합니다.
버벌 브랜딩 컨설팅에 실질적으로 활용할 수 있는 인사이트를 제공합니다.
반드시 JSON 형식으로만 응답하세요."""

    verbals_text = ""
    for bv in brand_verbals:
        v = bv.get("verbal", {})
        verbals_text += f"""
### {bv['name']}
- 브랜드 정의: {v.get('brand_definition', 'N/A')}
- 태그라인: {v.get('tagline', 'N/A')}
- 핵심 메시지: {', '.join(v.get('key_messages', []))}
- 자주 사용하는 단어: {', '.join(v.get('frequently_used_words', []))}
- 톤앤매너: {v.get('tone_of_voice', 'N/A')}
"""

    prompt = f"""다음은 "{category}" 시장의 경쟁사 브랜드 버벌 분석 결과입니다. 이를 비교 분석해주세요.

{verbals_text}

다음 JSON 형식으로 비교 분석 결과를 작성해주세요:
{{
    "common_keywords": ["시장 내 브랜드들이 공통적으로 많이 사용하는 키워드/표현들"],
    "differentiating_keywords": {{
        "브랜드명": ["해당 브랜드만 특징적으로 사용하는 키워드/표현들"]
    }},
    "verbal_positioning_map": {{
        "브랜드명": "버벌 포지셔닝 요약 (한 줄)"
    }},
    "tone_spectrum": "시장 전체의 톤앤매너 스펙트럼 분석 (2~3문장)",
    "verbal_whitespace": "시장 내 아직 활용되지 않은 버벌 영역/기회 (2~3문장)",
    "key_insights": ["버벌 전략 수립에 유용한 핵심 인사이트 3~5개"]
}}"""

    result = _call_llm(system, prompt, max_tokens=8192)

    try:
        if "```json" in result:
            result = result.split("```json")[1].split("```")[0]
        elif "```" in result:
            result = result.split("```")[1].split("```")[0]
        return json.loads(result.strip())
    except (json.JSONDecodeError, IndexError):
        return {"common_keywords": [], "differentiating_keywords": {}, "key_insights": [result]}
