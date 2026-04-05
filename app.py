"""브랜드 리서치 자동화 도구 - Streamlit 메인 앱"""

from __future__ import annotations

import sys
import os
import streamlit as st

# 프로젝트 루트를 path에 추가
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import GROQ_API_KEY, NAVER_CLIENT_ID, SERPAPI_KEY, NOTION_TOKEN
from collectors.naver import collect_naver_news, collect_naver_blogs
from collectors.naver_datalab import get_search_trend
from collectors.google_search import collect_google_data
from collectors.google_trends import collect_trends_data
from collectors.website_scraper import scrape_competitors
from analyzers.market_analyzer import generate_search_queries, analyze_market
from analyzers.competitor_finder import find_competitors
from analyzers.verbal_analyzer import analyze_single_brand_verbal, analyze_verbal_comparison
from exporters.markdown_exporter import generate_markdown_report, get_markdown_content
from exporters.notion_exporter import export_to_notion

# ── 페이지 설정 ──
st.set_page_config(
    page_title="브랜드 리서치 자동화",
    page_icon="🔍",
    layout="wide",
)

st.title("🔍 브랜드 리서치 자동화 도구")
st.caption("시장 카테고리를 입력하면 마켓 리서치 → 경쟁사 리스트업 → 버벌 분석을 자동으로 수행합니다.")

# ── API 키 상태 확인 ──
with st.sidebar:
    st.header("⚙️ API 설정 상태")

    api_status = {
        "Groq AI (무료)": bool(GROQ_API_KEY),
        "Naver Developers (무료)": bool(NAVER_CLIENT_ID),
        "SerpAPI / Google (무료)": bool(SERPAPI_KEY),
        "Notion (무료)": bool(NOTION_TOKEN),
    }

    for name, connected in api_status.items():
        if connected:
            st.success(f"✅ {name}")
        else:
            st.warning(f"⚠️ {name} — .env 파일에 키를 입력하세요")

    if not GROQ_API_KEY:
        st.error("❌ Groq API 키가 필수입니다. .env 파일을 확인하세요.")

    st.divider()
    st.caption("API 키는 프로젝트 루트의 `.env` 파일에서 관리합니다.")

# ── 입력 폼 ──
col1, col2 = st.columns([2, 1])
with col1:
    category = st.text_input(
        "시장 카테고리",
        placeholder="예: 더마 코스메틱, 도메스틱 여성 패션브랜드, 청소 관련 리빙 용품 브랜드",
    )
with col2:
    context = st.text_input(
        "추가 컨텍스트 (선택)",
        placeholder="예: 국내 중저가 시장, 2030 타겟",
    )

start_button = st.button("▶ 리서치 시작", type="primary", disabled=not (category and GROQ_API_KEY))

# ── 메인 리서치 플로우 ──
if start_button:
    # 결과 저장용
    results = {}

    # ── Step 1: 검색어 생성 ──
    progress = st.container()
    with progress:
        status = st.status("리서치를 시작합니다...", expanded=True)

        with status:
            st.write("**Step 1/4** — 검색 쿼리 생성 중...")
            queries = generate_search_queries(category, context)
            results["queries"] = queries
            st.write(f"✅ 한국어 쿼리 {len(queries.get('korean', []))}개, 영어 쿼리 {len(queries.get('english', []))}개 생성 완료")

            # ── Step 2: 데이터 수집 ──
            st.write("**Step 2/4** — 마켓 데이터 수집 중...")

            collected = {}

            # 네이버 데이터
            if NAVER_CLIENT_ID:
                st.write("  📰 네이버 뉴스 수집 중...")
                collected["naver_news"] = collect_naver_news(queries.get("korean", []))
                st.write(f"  → 뉴스 {len(collected['naver_news'])}건 수집")

                st.write("  📝 네이버 블로그 수집 중...")
                collected["naver_blogs"] = collect_naver_blogs(queries.get("korean", []))
                st.write(f"  → 블로그 {len(collected['naver_blogs'])}건 수집")

                st.write("  📊 네이버 검색 트렌드 수집 중...")
                collected["naver_trends"] = get_search_trend(queries.get("trend_keywords_kr", []))
            else:
                collected["naver_news"] = []
                collected["naver_blogs"] = []
                st.write("  ⚠️ 네이버 API 키 없음 — 건너뜀")

            # Google 데이터
            if SERPAPI_KEY:
                st.write("  🌐 Google 검색 데이터 수집 중...")
                google_data = collect_google_data(queries.get("english", []), queries.get("korean", []))
                collected["google_results"] = google_data.get("results", [])
                st.write(f"  → Google 결과 {len(collected['google_results'])}건 수집")
            else:
                collected["google_results"] = []
                st.write("  ⚠️ SerpAPI 키 없음 — 건너뜀")

            # Google Trends
            st.write("  📈 Google Trends 데이터 수집 중...")
            collected["trends"] = collect_trends_data(
                queries.get("trend_keywords_kr", []),
                queries.get("trend_keywords_en", []),
            )

            # 시장 분석
            st.write("  🧠 AI 시장 분석 중...")
            market_analysis = analyze_market(category, collected)
            results["market"] = market_analysis
            st.write("✅ 마켓 리서치 완료")

            # ── Step 3: 경쟁사 리스트업 ──
            st.write("**Step 3/4** — 경쟁사 리스트업 중...")
            all_articles = collected.get("naver_news", []) + collected.get("google_results", [])
            competitors = find_competitors(category, market_analysis, all_articles)
            results["competitors"] = competitors
            st.write(f"✅ 경쟁사 {len(competitors)}개 리스트업 완료")

            # 경쟁사 웹사이트 스크래핑
            st.write("  🌐 경쟁사 웹사이트 수집 중...")
            scraped = scrape_competitors(competitors)

            # ── Step 4: 버벌 분석 ──
            st.write("**Step 4/4** — 경쟁사 버벌 분석 중...")
            brand_verbals = []
            for i, comp in enumerate(competitors):
                name = comp.get("name", f"브랜드 {i+1}")
                st.write(f"  🔤 {name} 버벌 분석 중... ({i+1}/{len(competitors)})")

                scraped_data = next((s for s in scraped if s["name"] == name), None)
                verbal = analyze_single_brand_verbal(name, scraped_data)
                brand_verbals.append({"name": name, "verbal": verbal})

            results["brand_verbals"] = brand_verbals

            # 비교 분석
            st.write("  🔄 경쟁사 간 버벌 비교 분석 중...")
            comparison = analyze_verbal_comparison(category, brand_verbals)
            results["comparison"] = comparison

            status.update(label="✅ 리서치 완료!", state="complete", expanded=False)

    # ── 결과 표시 (탭) ──
    st.divider()

    tab1, tab2, tab3 = st.tabs(["📊 마켓 리서치", "🏢 경쟁사 목록", "🔤 버벌 분석"])

    with tab1:
        market = results.get("market", {})
        st.subheader("시장 개요")
        st.write(market.get("market_overview", ""))

        col_a, col_b = st.columns(2)
        with col_a:
            st.subheader("주요 트렌드")
            for trend in market.get("key_trends", []):
                st.markdown(f"- {trend}")

            st.subheader("핵심 키워드")
            keywords = market.get("key_keywords", [])
            if keywords:
                st.write(" ".join([f"`{kw}`" for kw in keywords]))

        with col_b:
            st.subheader("소비자 인사이트")
            for insight in market.get("consumer_insights", []):
                st.markdown(f"- {insight}")

            st.subheader("기회 & 위협")
            for opp in market.get("opportunities", []):
                st.markdown(f"- 🟢 {opp}")
            for threat in market.get("threats", []):
                st.markdown(f"- 🔴 {threat}")

    with tab2:
        comps = results.get("competitors", [])
        if comps:
            for comp in comps:
                with st.expander(f"**{comp.get('rank', '')}. {comp.get('name', '')}** ({comp.get('name_en', '')}) — {comp.get('market_position', '')}"):
                    st.write(f"**설명**: {comp.get('description', '')}")
                    st.write(f"**규모**: {comp.get('estimated_scale', '')}")
                    st.write(f"**핵심 강점**: {comp.get('key_strength', '')}")
                    st.write(f"**웹사이트**: {comp.get('website', '')}")

    with tab3:
        bvs = results.get("brand_verbals", [])
        comp_analysis = results.get("comparison", {})

        # 비교 분석 요약
        st.subheader("버벌 비교 분석 요약")

        common_kw = comp_analysis.get("common_keywords", [])
        if common_kw:
            st.write("**공통 키워드**: " + " ".join([f"`{kw}`" for kw in common_kw]))

        whitespace = comp_analysis.get("verbal_whitespace", "")
        if whitespace:
            st.info(f"**버벌 화이트스페이스**: {whitespace}")

        insights = comp_analysis.get("key_insights", [])
        if insights:
            st.subheader("핵심 인사이트")
            for i, insight in enumerate(insights, 1):
                st.markdown(f"{i}. {insight}")

        st.divider()

        # 개별 브랜드 버벌
        st.subheader("브랜드별 버벌 상세")
        for bv in bvs:
            verbal = bv.get("verbal", {})
            diff_kw = comp_analysis.get("differentiating_keywords", {}).get(bv["name"], [])

            with st.expander(f"**{bv['name']}**"):
                st.write(f"**브랜드 정의**: {verbal.get('brand_definition', 'N/A')}")
                st.write(f"**태그라인**: {verbal.get('tagline', 'N/A')}")
                st.write(f"**브랜드 스토리**: {verbal.get('brand_story', 'N/A')}")
                st.write(f"**톤앤매너**: {verbal.get('tone_of_voice', 'N/A')}")

                msgs = verbal.get("key_messages", [])
                if msgs:
                    st.write("**핵심 메시지**:")
                    for msg in msgs:
                        st.markdown(f"- {msg}")

                words = verbal.get("frequently_used_words", [])
                if words:
                    st.write("**자주 사용하는 단어**: " + " ".join([f"`{w}`" for w in words]))

                if diff_kw:
                    st.write("**차별화 키워드**: " + " ".join([f"`{kw}`" for kw in diff_kw]))

    # ── 내보내기 ──
    st.divider()
    col_dl, col_notion = st.columns(2)

    with col_dl:
        md_content = get_markdown_content(
            category, market_analysis, competitors, brand_verbals, comparison
        )
        st.download_button(
            label="📥 마크다운 리포트 다운로드",
            data=md_content,
            file_name=f"brand_research_{category.replace(' ', '_')}.md",
            mime="text/markdown",
        )

        # 파일로도 저장
        filepath = generate_markdown_report(
            category, market_analysis, competitors, brand_verbals, comparison
        )
        st.caption(f"파일 저장 완료: `{filepath}`")

    with col_notion:
        if NOTION_TOKEN:
            if st.button("📤 노션으로 내보내기"):
                with st.spinner("노션 페이지 생성 중..."):
                    notion_url = export_to_notion(
                        category, market_analysis, competitors, brand_verbals, comparison
                    )
                if notion_url:
                    st.success(f"✅ 노션 페이지 생성 완료!")
                    st.markdown(f"[📄 노션에서 열기]({notion_url})")
                else:
                    st.error("노션 페이지 생성 실패. API 키와 데이터베이스 ID를 확인하세요.")
        else:
            st.warning("노션 내보내기를 사용하려면 .env에 NOTION_TOKEN과 NOTION_DATABASE_ID를 설정하세요.")
