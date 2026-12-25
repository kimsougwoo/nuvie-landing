# -*- coding: utf-8 -*-
"""비치 소품 /props — 스튜디오 인벤토리 재설계 계약 (2026-12-17)."""
import io
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def _read(name):
    return (ROOT / name).read_text(encoding="utf-8")


def test_props_editorial_inventory_structure():
    html = _read("props.html")
    for old in ('class="banner"', 'class="layout"', 'class="rail"', 'class="cta"'):
        assert old not in html, old
    for banned in ("THIS ROOM", "사진첨부 예정", "📍"):
        assert banned not in html, banned

    # 탭 기능 계약
    assert html.count('role="tab"') == 2
    assert 'role="tablist"' in html
    for r in ("a", "b"):
        assert f'id="tab-{r}"' in html
        assert f'id="panel-{r}"' in html
        assert f'aria-controls="panel-{r}"' in html
        assert f'href="#{r}"' in html
        assert f'data-room="{r}"' in html
    assert 'A룸 소품' in html and '<b>13</b>' in html and '동양풍 · 블랙 호리존' in html
    assert 'B룸 소품' in html and '<b>20</b>' in html and '화이트 티타임 카페' in html

    # 히어로·JS 계약
    for hid in ("heroImg", "heroTitle", "heroLead", "heroCaveat"):
        assert f'id="{hid}"' in html, hid
    assert 'id="heroNote"' not in html, "탭과 중복되는 안내 문구 제거(2026-12-25 UI 정리)"
    assert 'id="heroImg" src="/img/hero.jpg"' in html
    assert "/img/galB-1003-1.jpg" in html
    assert "hashchange" in html and "ArrowRight" in html and "ArrowLeft" in html
    assert "syncSideHeight" in html and "--sideh" in html
    assert "themeBtn" in html

    # 계측·메타 유지
    assert 'rel="canonical" href="https://www.nuviestudio.com/props"' in html
    assert "<title>비치 소품 · 조명·가구·원단 — 누비 스튜디오</title>" in html
    assert '<script src="/analytics-guard.js"></script>' in html
    assert "G-53WEQ1DGXG" in html and "fbq('init', '1062603212821765')" in html
    assert "<noscript>" in html
    assert "070-8211-1103" in html and "(10:00~19:00)" in html


def test_props_facts_match_props_json():
    doc = json.loads(_read("props.json"))
    html = _read("props.html")
    for room in doc["rooms"]:
        for it in room["items"]:
            assert it["name"] in html, it["name"]
            if it.get("sub"):
                assert it["sub"] in html, it["sub"]
    for room in ("a", "b"):
        for row in doc["paid"][room]:
            assert row["name"] in html and row["price"] in html
            if row.get("benefit"):
                assert row["benefit"] in html
        for it in doc["equipment"][room]:
            assert it["name"] in html
            assert f'/img/props/{it["id"]}.webp' in html
        eq_n = len(doc["equipment"][room])
        assert f"장비 {eq_n}종" in html
        items_n = next(r for r in doc["rooms"] if r["slug"] == room)["items"]
        assert f"소품 {len(items_n)}종" in html
    for f in doc["fabrics"]:
        assert f["name"] in html and f["color"] in html
    for s in (
        "3종 모두 추가 시 최대 +25,000원 (대관료 별도)",
        "추가 시 최대 +5,000원 (대관료 별도)",
        "대관 1회당 · 이용 시간과 무관",
        "14색 · 폭·길이는 현장 확인",
        "원단 (A룸 전용 · 무료)",
        "무료 27", "유료 3", "무료 26", "유료 1",
    ):
        assert s in html, s
    # 사진 없는 소품 전부 타이포 인덱스로(빈 카드 0)
    assert html.count('class="props-index props-index--') == 2
    assert len(re.findall(r'<ul class="props-index props-index--3">.*?</ul>', html, re.S)) == 1
    assert len(re.findall(r'<ul class="props-index props-index--2">.*?</ul>', html, re.S)) == 1
    assert html.count('class="props-paid-row"') == 4


def test_props_css_new_block_is_isolated_and_craft_clean():
    css = _read("props.css")
    block = css[css.index("/* 비치 소품 — 스튜디오 인벤토리"):]
    assert ".props-wrap{" in block and "max-width:1380px" in block
    for banned in ("box-shadow", "linear-gradient", "radial-gradient", "backdrop-filter", "outline:none", "outline:0", "border-left:2px", "border-left:3px"):
        assert banned not in block, banned
    for need in (
        "grid-template-columns:repeat(4,minmax(0,1fr))",
        ".props-paid-photo{display:block;width:100%;aspect-ratio:1/1;background:#EFEFED;",
        ".props-eq-photo{display:block;aspect-ratio:3/2;background:#F0F0EE;overflow:hidden}",
        ".props-index--3{grid-template-columns:repeat(3,minmax(0,1fr))}",
        ".props-index--2{grid-template-columns:repeat(2,minmax(0,1fr))}",
        "grid-template-columns:repeat(7,minmax(0,1fr))",
        "grid-template-columns:repeat(5,minmax(0,1fr))",
        "grid-template-columns:repeat(3,minmax(0,1fr))",
    ):
        assert need in block, need
    # setup 블록은 그대로 (경계는 기존 .fgroup{ 구분자 유지)
    start = css.index("/* 배경 세팅 — 스튜디오 플레이트 인덱스")
    end = css.index(".fgroup{", start)
    setup = css[start:end]
    assert ".setup-hero-grid" in setup and ".setup-guide-grid" in setup
    assert ".props-" not in setup
