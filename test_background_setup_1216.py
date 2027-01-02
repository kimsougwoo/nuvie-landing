# -*- coding: utf-8 -*-
"""배경 세팅 템플릿 페이지 — 블랙호리존 8종·동양풍존 2종, 스튜디오 플레이트 인덱스(3:4/3:2) 레이아웃."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent

EXPECTED = [
    ("A-BH-01", "landscape", "/img/setup/cherry.jpg", "분홍 꽃 가지와 푸른빛 천, 바위 소품을 배치한 세팅"),
    ("A-BH-02", "portrait", "/img/setup/moon.jpg", "흰 우산과 보랏빛 천, 대나무·조명을 더한 세팅"),
    ("A-BH-03", "portrait", "/img/setup/dowon.jpg", "서예 천과 화초, 바위를 배치한 도원 세팅"),
    ("A-BH-04", "portrait", "/img/setup/white-bamboo.jpg", "흰 천과 대나무, 원목 의자로 꾸민 세팅"),
    ("A-BH-05", "portrait", "/img/setup/pastel-fan.jpg", "연두·분홍 천과 부채, 연꽃·갈대를 배치한 세팅"),
    ("A-BH-06", "portrait", "/img/aset-1001-3.jpg", "붉은 천과 해골 소품을 더한 할로윈 세팅"),
    ("A-BH-07", "landscape", "/img/setup/green-bamboo.jpg", "흰 천과 초록 망사, 대나무·원목 소반으로 꾸민 세팅"),
    ("A-BH-08", "landscape", "/img/setup/moon-umbrella.jpg", "원형 목재 프레임과 보랏빛 우산, 서예 천으로 꾸민 세팅"),
    ("A-DY-01", "landscape", "/img/galA-1001-7-wide.jpg", "푸른 원창과 붉은 천, 해골 소품으로 꾸민 세팅"),
    ("A-DY-02", "landscape", "/img/setup/dongyang-01.jpg", "원형 원창과 서예 천, 검 소품을 배치한 동양풍 세팅"),
]

EXPECTED_CLASS = [
    "setup-item setup-item--land",
    "setup-item setup-item--port",
    "setup-item setup-item--port",
    "setup-item setup-item--port",
    "setup-item setup-item--port",
    "setup-item setup-item--port",
    "setup-item setup-item--land",
    "setup-item setup-item--land",
    "setup-item setup-item--land",
    "setup-item setup-item--land",
]


def _read(name):
    return (ROOT / name).read_text(encoding="utf-8")


def _cards(html):
    return re.findall(
        r'<figure class="(setup-item[^"]*)" data-template="([^"]+)">(.*?)</figure>',
        html, re.S)


def _setup_css():
    css = _read("props.css")
    start = css.index("/* 배경 세팅 — 스튜디오 플레이트 인덱스")
    end = css.index(".fgroup{", start)
    return css[start:end]


def test_props_page_has_only_a_and_b_room_tabs():
    html = _read("props.html")
    assert html.count('role="tab"') == 2
    assert 'id="tab-setup"' not in html
    assert 'id="panel-setup"' not in html
    assert "/background-setup" in html  # 상단 내비게이션에서 독립 페이지로 이동


def test_background_setup_has_two_zone_sections_and_eight_templates():
    html = _read("background-setup.html")
    assert '<link rel="canonical" href="https://www.nuviestudio.com/background-setup">' in html
    assert '<script src="/analytics-guard.js"></script>' in html

    sections = re.findall(r'<section class="setup-zone" id="([^"]+)">(.*?)</section>', html, re.S)
    assert [sid for sid, _ in sections] == ["setup-black-horizon", "setup-dongyang"]
    bh, dy = sections[0][1], sections[1][1]
    assert "<h2>블랙호리존</h2>" in bh and "템플릿 8종" in bh
    assert "<h2>동양풍존</h2>" in dy and "템플릿 2종" in dy
    assert 'class="setup-index"' in bh and 'class="setup-index"' in dy

    # 행 래퍼 구조: BH 1행 lead(가로+세로 2:1) + 2행 grid(세로 4장), DY pair(가로 2장)
    row_re = r'<div class="(setup-row[^"]*)">\n(.*?)\n            </div>'
    bh_rows = re.findall(row_re, bh, re.S)
    assert [c for c, _ in bh_rows] == ["setup-row setup-row--lead", "setup-row setup-row--grid", "setup-row setup-row--pair"]
    assert len(_cards(bh_rows[0][1])) == 2 and len(_cards(bh_rows[1][1])) == 4 and len(_cards(bh_rows[2][1])) == 2
    dy_rows = re.findall(row_re, dy, re.S)
    assert [c for c, _ in dy_rows] == ["setup-row setup-row--pair"]
    assert len(_cards(dy_rows[0][1])) == 2

    cards = _cards(html)
    assert len(cards) == 10
    assert len(_cards(bh)) == 8
    assert len(_cards(dy)) == 2
    for (tag, orientation, src, caption), (cls, actual_tag, body), expected_cls in zip(
            EXPECTED, cards, EXPECTED_CLASS):
        assert actual_tag == tag
        assert cls == expected_cls
        assert f'<span class="setup-tag">{tag}</span>' in body
        assert f'<span class="setup-desc">{caption}</span>' in body
        img = re.search(r'<img src="([^"]+)"[^>]*alt="([^"]*)"', body)
        assert img.group(1) == src and (ROOT / src.lstrip("/")).exists(), src
        assert "A룸" in img.group(2)
        for banned in ("사이클로라마", "유일", "가성비", "프라이빗"):
            assert banned not in img.group(2) and banned not in body

    # cherry 사진은 블랙호리존 A-BH-01에만, 동양풍존 A-DY-01·02는 원창 세팅 사진
    assert [src for _, _, src, _ in EXPECTED].count("/img/setup/cherry.jpg") == 1
    assert [src for _, _, src, _ in EXPECTED].count("/img/galA-1001-7-wide.jpg") == 1
    assert [src for _, _, src, _ in EXPECTED].count("/img/setup/dongyang-01.jpg") == 1
    assert [tag for tag, o, _, _ in EXPECTED if o == "landscape"] == ["A-BH-01", "A-BH-07", "A-BH-08", "A-DY-01", "A-DY-02"]
    assert sum(1 for _, _, body in cards if 'src="/img/setup/cherry.jpg"' in body) == 1
    assert sum(1 for _, _, body in cards if 'src="/img/galA-1001-7-wide.jpg"' in body) == 1
    assert sum(1 for _, _, body in cards if 'src="/img/setup/dongyang-01.jpg"' in body) == 1


def test_setup_gallery_is_editorial_index_without_cards_or_rail():
    html = _read("background-setup.html")
    # 카드 박스·중첩 카드·우측 레일·하단 중복 CTA 밴드 제거
    assert 'class="rail"' not in html
    assert 'class="cta"' not in html
    assert 'class="layout"' not in html
    assert 'class="banner"' not in html
    assert 'class="setup-card' not in html
    assert 'class="setup-ask"' not in html
    assert 'class="setup-thumb"' not in html
    assert html.count('class="setup-format"') == 1
    assert html.count('class="setup-example"') == 1
    assert 'class="setup-format"><b>예약 기준</b>' in html
    assert html.count('class="setup-hero"') == 1
    assert html.count('class="setup-hero-photo"') == 1
    assert "📍" not in html

    # 문의 안내는 갤러리 아래 별도 에디토리얼 가이드 밴드(그리드 안 중첩 카드 아님)
    guide_at = html.index('class="setup-guide"')
    assert guide_at > html.index('id="setup-dongyang"')
    guide = html[html.index('<section class="setup-guide"'):]
    guide = guide[:guide.index("</section>") + len("</section>")]
    assert 'class="setup-format"' in guide
    assert 'class="setup-example"' in guide
    assert 'href="/#availability"' in guide
    assert "<h2 id=\"setup-guide-title\">이용 방식과 요금</h2>" in guide
    grid = re.search(
        r'<section class="setup-zone" id="setup-black-horizon">.*?<div class="setup-index">(.*?)</div>\s*</section>',
        html, re.S).group(1)
    assert 'class="setup-guide"' not in grid and 'class="setup-format"' not in grid

    # 히어로 점프 라벨은 props.json 개수에서 동적으로 생성(하드코딩 06/02 금지)
    zones = json.loads(_read("props.json"))["setupZones"]
    jump = re.search(r'<nav class="setup-jump"[^>]*>(.*?)</nav>', html, re.S).group(1)
    assert "setup-jump-no" not in html
    for z in zones:
        assert f'<a href="#{z["id"]}"><span class="setup-jump-name">{z["title"]}</span>' \
               f'<span class="setup-jump-count">템플릿 {len(z["items"])}종</span></a>' in jump
    assert jump.count("<a href=") == len(zones)


def test_background_setup_copy_and_layout_css():
    html = _read("background-setup.html")
    assert "소품과 천, 가구를 옮겨 장면에 맞게 꾸민 A룸 배경 세팅입니다." in html
    assert "블랙호리존과 동양풍존에서 연출을 골라 보세요." in html
    assert 'class="setup-free"' not in html
    assert "맞춤 세팅과 신규 배경 제작" not in html
    assert '<p class="setup-notice">기본 세팅 24,000원 · 템플릿 세팅 1개 48,000원 · 2개 이상 템플릿당 40,000원(2개 80,000원)<br>신규 커스텀 세팅은 상담 후 견적 · 모든 요금 부가세 포함, 대관료는 별도입니다.<br>원단·소품 직접 배치는 무료로 그대로 운영합니다.</p>' in html
    assert "2026년 12월 31일 이전 이용분" not in html
    assert "<b>원단·소품 직접 배치 · 무료</b>" in html
    assert "<b>기본 세팅 · 24,000원</b>" in html
    assert "<b>템플릿 세팅 · 1개 48,000원</b>" in html
    assert "<b>신규 커스텀 세팅 · 가격 상담 필요</b>" in html
    assert "100,000원" not in html
    assert '<p class="setup-install">모든 요금은 부가세 포함이며 대관료는 별도입니다.<br>유료 세팅의 세팅 및 철거는 예약하신 시간 안에 진행됩니다.</p>' in html
    assert "실질 촬영 시간은 줄어들지 않습니다." in html
    assert "유료 세팅(기본·템플릿)은 최소 1일 전까지 세팅 가능 여부를 확인해 주세요." in html
    assert "확정 후 다른 템플릿·옵션으로 변경할 수 없으며, 이에 따른 환불도 불가합니다." in html
    assert "유료 세팅 비용은 이용 당일 세팅 전 현장에서 아워플레이스 추가결제로 결제합니다." in html
    assert "2시간 예약은 템플릿 1개, 3시간 이상 예약은 템플릿 2개까지 권장합니다.<br>템플릿 수는 결제하신 이용 시간을 기준으로 합니다." in html
    assert '<p class="setup-format"><b>예약 기준</b> 2시간 예약: 템플릿 1개 / 3시간 이상 예약: 템플릿 2개까지 권장 / 3개 이상: 예약 전 문의 · 유료 세팅 최소 1일 전 확인 / 신규 커스텀 최소 1주 전 상담</p>' in html
    assert '<p class="setup-example">예: 3시간 예약 · 템플릿 2개 선택 시 템플릿 이용료 80,000원 (부가세 포함, 대관료 별도)</p>' in html
    assert "A룸의 블랙호리존·동양풍존에서 소품과 천, 가구를 바꿔 연출한 배경 세팅입니다.<br>한 번 만든 배경은 템플릿으로 등록되어 언제든 요청할 수 있습니다. 시즌 한정 템플릿은 추후 안내합니다." in html
    assert "연출 예시는 참고용이며" in html
    for forbidden in ("자사몰", "프리미엄", "사이클로라마", "유일", "가성비", "프라이빗"):
        assert forbidden not in html, forbidden
    assert 'class="setup-note-card"' not in html
    assert 'class="setup-card wide' not in html

    css = _read("props.css")
    setup = _setup_css()
    assert ".setup-format" in setup and ".setup-example" in setup
    assert ".setup-note-card" not in setup
    assert "aspect-ratio:4/5" not in setup
    assert "aspect-ratio:3/4" in setup
    assert ".setup-item--land .setup-frame{aspect-ratio:3/2}" in setup
    assert "object-fit:cover" in setup
    assert ".setup-row--lead{grid-template-columns:minmax(0,2fr) minmax(0,1fr)}" in setup
    assert ".setup-row--grid{grid-template-columns:repeat(4,minmax(0,1fr))}" in setup
    assert ".setup-row--pair{grid-template-columns:repeat(2,minmax(0,1fr))}" in setup
    assert ".setup-row--grid{grid-template-columns:repeat(2,minmax(0,1fr))}" in setup
    assert ".setup-row--lead,.setup-row--grid,.setup-row--pair{grid-template-columns:minmax(0,1fr)}" in setup
    # 태그 12px 내외 + tabular
    tag = re.search(r'\.setup-tag\{[^}]*\}', setup).group(0)
    assert "font-size:12px" in tag and "font-variant-numeric:tabular-nums" in tag and "color:var(--dim)" in tag
    # 히어로 무료 전환 안내 강조 + 설치·철거 별도 줄 강조 (색·바·그림자 없이 타이포)
    notice = re.search(r'\.setup-notice\{[^}]*\}', setup).group(0)
    assert "color:var(--ink)" in notice and "font-weight:600" in notice
    assert "background" not in notice and "border-left" not in notice and "box-shadow" not in notice
    install = re.search(r'\.setup-guide-copy \.setup-install\{[^}]*\}', setup).group(0)
    assert "color:var(--ink)" in install and "font-weight:600" in install
    # 존 점프 라벨 확대: 존 이름 18px, 템플릿 N종 14px
    jump_a = re.search(r'\.setup-jump a\{[^}]*\}', setup).group(0)
    jump_c = re.search(r'\.setup-jump-count\{[^}]*\}', setup).group(0)
    assert "font-size:18px" in jump_a and "flex-wrap:wrap" in jump_a
    assert "font-size:14px" in jump_c
    # 카드 상자·그림자·중첩 금지 + 문의 형식 글자 크기 15.5px 이상 유지
    assert "box-shadow" not in setup
    assert "border-radius" not in setup
    assert ".setup-frame{border" not in setup and ".setup-item{border" not in setup
    fmt = re.search(r'\.setup-format\{[^}]*font-size:([^;}]+)', setup).group(1)
    m = re.search(r'(\d+(?:\.\d+)?)px', fmt)
    assert m and float(m.group(1)) >= 15.5, fmt
    # 포커스 링을 지우지 않는다(전역 :focus-visible 규칙 유지)
    assert "outline:none" not in setup and "outline:0" not in setup
    assert ":focus-visible" in _read("styles.css")


def test_setup_zones_data_matches_page():
    doc = json.loads(_read("props.json"))
    zones = doc["setupZones"]
    assert [z["title"] for z in zones] == ["블랙호리존", "동양풍존"]
    assert [len(z["items"]) for z in zones] == [8, 2]
    items = [i for z in zones for i in z["items"]]
    assert [(i["tag"], i["orientation"], i["src"]) for i in items] == [
        (tag, orientation, src) for tag, orientation, src, _ in EXPECTED
    ]
    for it in items:
        if it["orientation"] == "landscape":
            assert it["width"] / it["height"] > 1
        else:
            assert it["width"] / it["height"] < 1


def test_top_navigation_and_sitemap_include_background_setup():
    for name in ("index.html", "a.html", "b.html", "props.html", "background-setup.html",
                 "room.template.html", "seo.template.html"):
        assert 'href="/background-setup"' in _read(name), name
    assert "https://www.nuviestudio.com/background-setup" in _read("sitemap.xml")


def test_background_setup_structured_data_and_llms():
    html = _read("background-setup.html")
    blocks = re.findall(r'<script type="application/ld\+json">\s*(.*?)\s*</script>', html, re.S)
    assert len(blocks) == 1
    graph = json.loads(blocks[0])["@graph"]
    service, crumb, item_list = graph
    assert service["@type"] == "Service" and service["url"] == "https://www.nuviestudio.com/background-setup"
    assert service["provider"]["@id"] == "https://www.nuviestudio.com/#business"
    assert [x["name"] for x in crumb["itemListElement"]] == ["누비 스튜디오", "배경 세팅"]
    assert item_list["numberOfItems"] == 10
    assert [x["item"]["name"] for x in item_list["itemListElement"]] == [
        "템플릿 " + tag for tag, _, _, _ in EXPECTED
    ]
    for x in item_list["itemListElement"]:
        image = x["item"]["image"]
        assert image.startswith("https://www.nuviestudio.com/")
        assert (ROOT / image.split("nuviestudio.com/", 1)[1]).exists(), image
    assert '<meta name="twitter:card" content="summary_large_image">' in html
    assert "부가세 포함" in html and "상담 후 견적" in html and "24,000원" in html and "48,000원" in html and "40,000원" in html
    assert "쿠폰" not in html and "자사몰" not in html and "오픈일" not in html
    for pat in (r'<meta name="description" content="([^"]+)"', r'<meta property="og:description" content="([^"]+)"',
                r'<meta name="twitter:description" content="([^"]+)"'):
        desc = re.search(pat, html).group(1)
        assert "48,000원" in desc and "40,000원" in desc and "대관료는 별도" in desc, desc
    assert "48,000원" in service["description"] and "대관료는 별도" in service["description"]
    llms = _read("llms.txt")
    assert "[배경 세팅](https://www.nuviestudio.com/background-setup)" in llms
    assert "원단·소품 직접 배치(기존 무료)는 그대로 무료입니다." in llms
    assert "기본 세팅 24,000원(원단 1색만)" in llms
    assert "템플릿 세팅 1개 48,000원·2개 이상은 템플릿당 40,000원(2개 80,000원)" in llms
    assert "신규 커스텀 세팅은 상담 후 견적(최소 1주 전 예약·상담)" in llms
    bg = llms[llms.index("## 배경 세팅"):llms.index("## 자주 묻는 질문")]
    assert "맞춤 세팅과 신규 배경 제작" not in bg
    assert "100,000" not in bg
    assert "유료 세팅은 최소 1일 전까지 가능 여부를 확인해 주세요." in bg
    assert "확정 후 다른 템플릿·옵션으로 변경과 환불은 불가합니다." in bg
    assert "2시간 예약은 템플릿 1개, 3시간 이상 예약은 템플릿 2개까지 권장하며 3개 이상은 예약 전 문의해 주세요." in bg
    assert "1시간 15분" not in html and "1시간 15분" not in bg
    for forbidden in ("자사몰", "프리미엄", "사이클로라마", "유일", "가성비", "프라이빗", "쿠폰"):
        assert forbidden not in html and forbidden not in bg, forbidden


def test_home_popup_setup_notice_present_and_current():
    html = _read("index.html").replace("\xa0", " ").replace("\u2060", "")
    for s in (
        'id="setupNoticePopup"',
        "NOTICE · 배경 세팅 이용 안내",
        "배경 세팅 이용 안내",
        "배경 세팅은 기본·템플릿·신규 커스텀 3가지 세팅 옵션과 무료 직접 배치가 있습니다.",
        "기본 세팅",
        "24,000원 (원단 1색만)",
        "템플릿 1개",
        "48,000원",
        "템플릿 2개",
        "80,000원 (템플릿당 40,000원)",
        "신규 커스텀 세팅",
        "상담 후 견적 · 최소 1주 전 예약·상담",
        "대관료",
        "별도 · 모든 요금 부가세 포함",
        "유료 세팅은 최소 1일 전까지 가능 여부를 확인해 주세요. 확정 후 다른 템플릿·옵션으로 변경과 환불은 불가합니다.",
        "세팅 비용은 이용 당일 세팅 전 현장에서 아워플레이스 추가결제로 결제합니다.",
        "배경 세팅 안내 보기",
        'href="/background-setup"',
        "setupNoticeClose2",
        "sessionStorage",
        "setTimeout(openPopup,6000)",
    ):
        assert s in html, s
    start = html.index('id="setupNoticePopup"')
    popup = html[start:html.index("</script>", start) + len("</script>")]
    for forbidden in ("쿠폰", "자사몰", "오픈일", "맞춤 세팅", "1시간 15분"):
        assert forbidden not in popup, forbidden
    css = _read("styles.css")
    assert ".nv-popup{" in css and ".nv-popup[hidden]{display:none}" in css
    assert ".nv-popup-actions{flex-direction:column}" in css


def test_background_setup_options_table_and_customer_voice():
    html = _read("background-setup.html")
    assert 'class="setup-compare"' in html
    assert 'class="setup-options-table"' in html
    assert '<th>구분</th><th>이용 요금</th><th>구성</th><th>진행 방식</th>' in html
    for s in (
        "<td>원단·소품 직접 배치</td>", '<td data-label="이용 요금">무료</td>',
        "<td>기본 세팅</td>", '<td data-label="이용 요금">24,000원</td>',
        "<td>템플릿 세팅</td>", '<td data-label="이용 요금">1개 48,000원<br>2개 이상은 템플릿당 40,000원<br>(2개 80,000원)</td>',
        "<td>신규 커스텀 세팅</td>", '<td data-label="이용 요금">가격 상담 필요</td>',
        "원단·소품·가구를 직접 배치하실 수 있습니다.",
        "세팅과 철거는 이용 시간 안에 직접 진행해 주시고, 사용하신 소품은 원래 자리로 돌려놓아 주세요.",
        "최소 1주 전 예약과 상담이 필요하며, 가능 여부와 견적은 상담 후 안내드립니다.",
        "모든 요금은 부가세 포함이며 대관료는 별도입니다. 유료 세팅 비용은 이용 당일 세팅 전 현장에서 아워플레이스 추가결제로 결제하며, 추가결제 완료 확인 후 세팅을 시작합니다.",
    ):
        assert s in html, s
    assert 'data-label="진행 방식"' in html
    css = _read("props.css")
    assert ".setup-options-table td[data-label]::before" in css
    assert ".setup-options-table thead{display:none}" in css
