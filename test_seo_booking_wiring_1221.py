# -*- coding: utf-8 -*-
"""2026-12-21 SEO 안내페이지 예약 클릭 계측 — 룸페이지(site.js)·허브(index.html)와 같은 배선 계약.

배경(주간 권고 rec_id=4a5c31f60282): 세션 +62%(325)에 book_click 8(-64%). «그 밖» 페이지 세션 168에
아워 이동이 1뿐 — SEO 페이지의 예약 버튼 동선에 계측 공백이 실측으로 확인됐다.
허브는 page='hub', 룸페이지는 page='room_a'/'room_b' 로 book_click 의 출처를 갈르므로,
SEO 페이지는 «seo_<slug>» 로 갈려야 세 비교 표면이 한 지표로 합산된다.
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent

HP = "hourplace.co.kr/place"
TPL = (ROOT / "seo.template.html").read_text(encoding="utf-8")


def _pages():
    return json.loads((ROOT / "seo_pages.json").read_text(encoding="utf-8"))["pages"]


def _hp_anchors(html_text):
    """href 에 아워플레이스 주소가 있는 <a> 태그 전체를 돌려준다."""
    return [m.group(0) for m in re.finditer(r"<a\b[^>]*>", html_text) if HP in m.group(0)]


# ── 생성물: 페이지별 data-book 배선 ─────────────────────────────────────
def test_every_seo_page_hourplace_anchor_has_data_book():
    """SEO 페이지의 아워 앵커 전부 data-book 을 가져야 한다 — 없으면 룸(a/b) 분해가 안 된다."""
    for page in _pages():
        html_text = (ROOT / f"{page['slug']}.html").read_text(encoding="utf-8")
        anchors = _hp_anchors(html_text)
        assert anchors, f"{page['slug']}: 아워플레이스 앵커가 없다"
        for tag in anchors:
            assert "data-book=" in tag, f"{page['slug']}: 계측 없는 아워 앵커 — {tag[:100]}"


def test_default_booking_anchor_room_matches_page_room():
    """기본 예약 앵커(사이드·본문 CTA)의 data-book == 페이지의 room."""
    for page in _pages():
        room = page.get("room") or "a"
        booking = page.get("booking") or "https://www.hourplace.co.kr/place/61823"
        html_text = (ROOT / f"{page['slug']}.html").read_text(encoding="utf-8")
        anchors = [t for t in _hp_anchors(html_text) if booking in t]
        assert anchors, f"{page['slug']}: 기본 예약 앵커({booking})가 없다"
        for tag in anchors:
            m = re.search(r'data-book="([^"]*)"', tag)
            assert m and m.group(1) == room, (
                f"{page['slug']}: 기본 예약 앵커 data-book 가 페이지 room({room})과 아니다 — {tag[:100]}"
            )


def test_booking_b_anchor_marks_room_b():
    """booking_b 있는 페이지의 «B룸 예약» 앵커는 data-book="b" — 룸 분해가 여기서 갈린다."""
    for page in _pages():
        if not page.get("booking_b"):
            continue
        html_text = (ROOT / f"{page['slug']}.html").read_text(encoding="utf-8")
        anchors = [t for t in _hp_anchors(html_text) if page["booking_b"] in t]
        assert anchors, f"{page['slug']}: B룸 예약 앵커({page['booking_b']})가 없다"
        for tag in anchors:
            assert 'data-book="b"' in tag, f"{page['slug']}: B룸 예약 앵커에 data-book=\"b\" 가 없다 — {tag[:100]}"


# ── 템플릿: attribution.js 로드와 인라인 계측 블록 ──────────────────────
def test_template_loads_attribution_without_defer():
    """룸페이지와 동일하게 무defer — utmParams·afterPaint·booking_intent 위임([data-book])을 받는다."""
    assert '<script src="/attribution.js"></script>' in TPL, (
        "seo.template.html 이 attribution.js 를 로드하지 않는다 — 계측 위임이 통째로 빠진다"
    )


def test_template_book_click_call_shape():
    """book_click gtag 호출 — 허브·룸페이지와 같은 4개 파라미터(room·transport_type·page·utm_content)."""
    assert ("gtag('event', 'book_click', { room: room, transport_type: 'beacon', "
            "page: PAGE_ORIGIN, utm_content: utmC })") in TPL


def test_template_meta_lead_and_ad_capture():
    """Meta Lead + Meta 픽셀 쿠키(_fbc/_fbp) ad_capture — 허브 trackBook 과 같은 병행 계측."""
    assert "fbq('track', 'Lead', { room: room })" in TPL
    assert "ad_capture" in TPL and "'_fbc'" in TPL and "'_fbp'" in TPL


def test_template_hourplace_click_carries_six_params():
    """HourplaceClick 6개 파라미터 — 허브와 «같은» 모양이어야 두 표면을 한 지표로 합산한다."""
    start = TPL.index("function hourplaceClick")
    block = TPL[start:start + 900]
    for param in ("destination_url", "button_location", "utm_source", "utm_medium",
                  "utm_campaign", "utm_content"):
        assert param in block, f"SEO 페이지 hourplaceClick 에 {param} 이 빠졌다"


def test_page_origin_derives_seo_slug():
    """허브 'hub'·룸 'room_<slug>' 와 같은 출처 구분 논리 — SEO 는 «seo_<slug>»."""
    assert "'seo_' + slug" in TPL, "PAGE_ORIGIN 이 'seo_' 접두로 파생되지 않는다"
    assert "location.pathname" in TPL and "PAGE_ORIGIN" in TPL


# ── 세 표면(허브·룸페이지·SEO) 파라미터 집합 일치 ──────────────────────
def test_book_click_param_sets_match_hub_room_seo():
    """파라미터 이름 기준 {room, transport_type, page, utm_content} 가 세곳 모두 같아야 한다."""
    hub = (ROOT / "index.html").read_text(encoding="utf-8")
    site = (ROOT / "site.js").read_text(encoding="utf-8")
    sets = []
    for src in (hub, site, TPL):
        m = re.search(r"gtag\('event',\s*'book_click',\s*\{([^}]*)\}", src)
        assert m, "book_click gtag 호출을 찾지 못했다"
        sets.append({p for p in re.findall(r"(\w+)\s*:", m.group(1))})
    assert sets[0] == sets[1] == sets[2] == {"room", "transport_type", "page", "utm_content"}, \
        f"세 표면의 book_click 파라미터 집합이 다르다: {sets}"


# ── 생성물 최신 ─────────────────────────────────────────────────────────
def test_build_seo_pages_check_is_current():
    """템플릿·생성기를 바꾼 뒤 재생성+커밋을 안 했으면 여기서 exit 1로 걸린다."""
    # ⚠️ encoding 을 명시하지 않으면 자식 stdout 을 cp949 로 읽어 한글에서 UnicodeDecodeError 가 난다
    #    (스레드 예외라 테스트는 통과하고 경고만 남아 진짜 오류를 가린다) — test_build_rooms.py 와 동일 관례.
    result = subprocess.run(
        [sys.executable, "build_seo_pages.py", "--check"],
        cwd=ROOT, capture_output=True, text=True,
        encoding="utf-8", errors="replace",
        env={**os.environ, "PYTHONIOENCODING": "utf-8"},
    )
    assert result.returncode == 0, (
        f"생성물이 최신이 아니다(build_seo_pages.py 실행+커밋 필요)\n"
        f"stdout={result.stdout}\nstderr={result.stderr}"
    )