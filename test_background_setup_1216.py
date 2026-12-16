# -*- coding: utf-8 -*-
"""배경 세팅 템플릿 페이지 — 블랙호리존 6종·동양풍존 2종, 원본 비율별(3:4/3:2) 카드 레이아웃."""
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
    ("A-DY-01", "landscape", "/img/galA-1001-7-wide.jpg", "푸른 원창과 붉은 천, 해골 소품으로 꾸민 세팅"),
    ("A-DY-02", "landscape", "/img/setup/dongyang-01.jpg", "원형 원창과 서예 천, 검 소품을 배치한 동양풍 세팅"),
]


def _read(name):
    return (ROOT / name).read_text(encoding="utf-8")


def _cards(html):
    return re.findall(
        r'<figure class="(setup-card(?: landscape)?)" data-template="([^"]+)">(.*?)</figure>',
        html, re.S)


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

    sections = re.findall(r'<section class="cat" id="([^"]+)">(.*?)</section>', html, re.S)
    assert [sid for sid, _ in sections] == ["setup-black-horizon", "setup-dongyang"]
    bh, dy = sections[0][1], sections[1][1]
    assert "<h2>블랙호리존</h2>" in bh and "템플릿 6종" in bh
    assert "<h2>동양풍존</h2>" in dy and "템플릿 2종" in dy
    assert 'class="setup-grid"' in bh
    assert 'class="setup-grid pair"' in dy

    cards = _cards(html)
    assert len(cards) == 8
    assert len(_cards(bh)) == 6
    assert len(_cards(dy)) == 2
    for (tag, orientation, src, caption), (cls, actual_tag, body) in zip(EXPECTED, cards):
        assert actual_tag == tag
        assert cls == ("setup-card landscape" if orientation == "landscape" else "setup-card")
        assert f'<span class="setup-tag">템플릿 {tag}</span>' in body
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
    assert [tag for tag, o, _, _ in EXPECTED if o == "landscape"] == ["A-BH-01", "A-DY-01", "A-DY-02"]
    assert sum(1 for _, _, body in cards if 'src="/img/setup/cherry.jpg"' in body) == 1
    assert sum(1 for _, _, body in cards if 'src="/img/galA-1001-7-wide.jpg"' in body) == 1
    assert sum(1 for _, _, body in cards if 'src="/img/setup/dongyang-01.jpg"' in body) == 1


def test_setup_ask_card_is_inside_black_horizon_grid():
    html = _read("background-setup.html")
    assert html.count('class="setup-ask"') == 1
    grid = re.search(
        r'<section class="cat" id="setup-black-horizon">.*?<div class="setup-grid">(.*?)</div>\s*</section>',
        html, re.S).group(1)
    assert 'class="setup-ask"' in grid


def test_background_setup_copy_and_layout_css():
    html = _read("background-setup.html")
    assert "소품과 천, 가구를 옮겨 장면에 맞게 꾸민 A룸 배경 세팅입니다." in html
    assert "블랙호리존과 동양풍존에서 연출을 골라 보세요." in html
    assert "현재는 무료로 진행 중이며, 문의해 주신 내용을 바탕으로 보유 중인 소품으로 시안을 준비해 보내드립니다." in html
    assert "보내드린 시안을 확인해 주신 뒤 추가로 원하시는 사항이 없으시면" in html
    assert "예약 당일 이용 시간 안에 설치와 철거까지 진행해 드립니다. 설치·철거 시간도 예약 시간에 포함됩니다." in html
    assert "캐릭터명(버전/이미지 첨부) / A룸 / 동양풍존·블랙호리존 중 선택" in html
    assert "예: 000 캐릭터 00버전 (이미지 첨부) / A룸 / 동양풍존 선택" in html
    assert "기존에 세팅했던 컨셉 사진을 순차적으로 업로드하고 있습니다." in html
    assert "연출 예시는 참고용이며" in html
    for forbidden in ("1월부터", "자사몰", "프리미엄", "사이클로라마", "유일", "가성비", "프라이빗"):
        assert forbidden not in html, forbidden
    assert 'class="setup-note-card"' not in html
    assert 'class="setup-card wide' not in html
    css = _read("props.css")
    assert ".setup-ask .setup-format" in css
    assert ".setup-ask .setup-example" in css

    css = _read("props.css")
    assert ".setup-note-card" not in css
    assert "aspect-ratio:4/5" not in css
    assert "aspect-ratio:3/4" in css
    assert ".setup-card.landscape .setup-thumb{aspect-ratio:3/2}" in css
    assert "object-fit:cover" in css
    assert "grid-template-columns:repeat(3,minmax(0,1fr))" in css
    assert "grid-auto-rows:1fr" in css
    assert ".setup-card.landscape{grid-column:span 2}" in css
    assert ".setup-grid.single" in css
    assert "grid-template-columns:repeat(2,minmax(0,1fr))" in css
    assert "grid-template-columns:1fr" in css
    assert "grid-auto-rows:auto" in css
    assert ".setup-card,.setup-card.landscape,.setup-ask{grid-column:span 1}" in css
    assert ".setup-ask{grid-column:span 1}" in css


def test_setup_zones_data_matches_page():
    doc = json.loads(_read("props.json"))
    zones = doc["setupZones"]
    assert [z["title"] for z in zones] == ["블랙호리존", "동양풍존"]
    assert [len(z["items"]) for z in zones] == [6, 2]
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
    assert item_list["numberOfItems"] == 8
    assert [x["item"]["name"] for x in item_list["itemListElement"]] == [
        "템플릿 " + tag for tag, _, _, _ in EXPECTED
    ]
    for x in item_list["itemListElement"]:
        image = x["item"]["image"]
        assert image.startswith("https://www.nuviestudio.com/")
        assert (ROOT / image.split("nuviestudio.com/", 1)[1]).exists(), image
    assert '<meta name="twitter:card" content="summary_large_image">' in html
    llms = _read("llms.txt")
    assert "[배경 세팅](https://www.nuviestudio.com/background-setup)" in llms
    assert "문의 형식: 캐릭터명(버전/이미지 첨부) / A룸 / 동양풍존·블랙호리존 중 선택." in llms
