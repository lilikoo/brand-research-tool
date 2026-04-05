"""마크다운 리포트 생성 모듈"""

from __future__ import annotations

import os
from datetime import datetime
from jinja2 import Environment, FileSystemLoader


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATE_DIR = os.path.join(BASE_DIR, "templates")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")


def generate_markdown_report(
    category: str,
    market_analysis: dict,
    competitors: list[dict],
    brand_verbals: list[dict],
    comparison: dict,
) -> str:
    """
    Jinja2 템플릿을 사용하여 마크다운 리포트 생성

    Returns:
        생성된 마크다운 파일 경로
    """
    env = Environment(loader=FileSystemLoader(TEMPLATE_DIR))
    template = env.get_template("report_template.md")

    rendered = template.render(
        category=category,
        date=datetime.now().strftime("%Y-%m-%d"),
        market=market_analysis,
        competitors=competitors,
        brand_verbals=brand_verbals,
        comparison=comparison,
    )

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_category = category.replace(" ", "_").replace("/", "_")
    filename = f"report_{safe_category}_{timestamp}.md"
    filepath = os.path.join(OUTPUT_DIR, filename)

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(rendered)

    return filepath


def get_markdown_content(
    category: str,
    market_analysis: dict,
    competitors: list[dict],
    brand_verbals: list[dict],
    comparison: dict,
) -> str:
    """마크다운 콘텐츠만 반환 (파일 저장 없이)"""
    env = Environment(loader=FileSystemLoader(TEMPLATE_DIR))
    template = env.get_template("report_template.md")

    return template.render(
        category=category,
        date=datetime.now().strftime("%Y-%m-%d"),
        market=market_analysis,
        competitors=competitors,
        brand_verbals=brand_verbals,
        comparison=comparison,
    )
