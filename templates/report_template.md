# {{ category }} 시장 - 브랜드 리서치 리포트

> 리서치 일자: {{ date }}

---

## 1. 시장 개요

{{ market.market_overview }}

### 시장 규모 & 성장
{{ market.market_size_and_growth | default('데이터 부족') }}

### 주요 트렌드
{% for trend in market.key_trends %}
- {{ trend }}
{% endfor %}

### 핵심 키워드
{% for kw in market.key_keywords %}
`{{ kw }}`{% if not loop.last %} {% endif %}
{% endfor %}

---

## 2. 소비자 인사이트

{% for insight in market.consumer_insights %}
- {{ insight }}
{% endfor %}

### 기회 요인
{% for opp in market.opportunities | default([]) %}
- {{ opp }}
{% endfor %}

### 위협 요인
{% for threat in market.threats | default([]) %}
- {{ threat }}
{% endfor %}

---

## 3. 경쟁사 리스트 (Top 10)

| 순위 | 브랜드 | 포지션 | 규모 | 핵심 강점 |
|------|--------|--------|------|-----------|
{% for comp in competitors %}
| {{ comp.rank }} | **{{ comp.name }}** ({{ comp.name_en }}) | {{ comp.market_position }} | {{ comp.estimated_scale }} | {{ comp.key_strength }} |
{% endfor %}

---

## 4. 경쟁사 버벌 분석

{% for bv in brand_verbals %}
### {{ loop.index }}. {{ bv.name }}

- **브랜드 정의**: {{ bv.verbal.brand_definition | default('N/A') }}
- **태그라인**: {{ bv.verbal.tagline | default('N/A') }}
- **브랜드 스토리**: {{ bv.verbal.brand_story | default('N/A') }}
- **톤앤매너**: {{ bv.verbal.tone_of_voice | default('N/A') }}
- **핵심 메시지**: {% for msg in bv.verbal.key_messages | default([]) %}{{ msg }}{% if not loop.last %}, {% endif %}{% endfor %}

- **자주 사용하는 단어**: {% for word in bv.verbal.frequently_used_words | default([]) %}`{{ word }}`{% if not loop.last %} {% endif %}{% endfor %}

{% endfor %}

---

## 5. 버벌 비교 분석

### 공통 키워드 (시장 전체)
{% for kw in comparison.common_keywords | default([]) %}
`{{ kw }}`{% if not loop.last %} {% endif %}
{% endfor %}

### 브랜드별 차별화 키워드
{% for brand, keywords in comparison.differentiating_keywords | default({}) | dictsort %}
- **{{ brand }}**: {% for kw in keywords %}`{{ kw }}`{% if not loop.last %} {% endif %}{% endfor %}

{% endfor %}

### 버벌 포지셔닝 맵
{% for brand, position in comparison.verbal_positioning_map | default({}) | dictsort %}
- **{{ brand }}**: {{ position }}
{% endfor %}

### 톤앤매너 스펙트럼
{{ comparison.tone_spectrum | default('N/A') }}

### 버벌 화이트스페이스 (미개척 영역)
{{ comparison.verbal_whitespace | default('N/A') }}

---

## 6. 핵심 인사이트 & 시사점

{% for insight in comparison.key_insights | default([]) %}
{{ loop.index }}. {{ insight }}
{% endfor %}

---

*본 리포트는 자동 수집된 데이터를 기반으로 AI가 분석한 결과입니다. 실제 컨설팅 시 추가 검증을 권장합니다.*
