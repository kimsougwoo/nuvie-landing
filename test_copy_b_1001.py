# -*- coding: utf-8 -*-
"""B묶음 문구·배치(포지셔닝 설계서 09-28 문구 그대로) — 대표 답 뒤 반영분 잠금.
⑦ /a 미리 알아두세요 네 가지·seo 제목 ⑧ 처음이세요 촬영 «첫 10분» ⑨ 자기 선별 블록 + FAQ 1문항
⑪ PC 헤더 B룸 예약(계측 배선)·PC 히어로 중복 «공간 보기» 숨김 ⑫ /a 예약 카드 아래 FAQ 바로가기."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).parent
HUB = (ROOT / "index.html").read_text(encoding="utf-8").replace(" ", " ").replace("\u2060", "")
A = (ROOT / "a.html").read_text(encoding="utf-8").replace(" ", " ").replace("\u2060", "")
B = (ROOT / "b.html").read_text(encoding="utf-8").replace(" ", " ").replace("\u2060", "")
CSS = (ROOT / "styles.css").read_text(encoding="utf-8")
SELF = "배경을 꾸미지 않고 찍으실 계획이라면, 세트가 완성된 스튜디오가 더 잘 맞으실 거예요."


def test_a_notes_and_seo_title():
    rooms = json.loads((ROOT / "rooms.json").read_text(encoding="utf-8"))
    a = next(r for r in rooms["rooms"] if r["slug"] == "a")
    # 11-22 대표 «제거 리스트» — A룸 상세에서는 전술 팁·치수를 뺀다(홈 «처음이세요»에는 유지).
    for line in ("먼저 찍고 싶은 한 컷을 정하고, 그 뒤에 둘 것 하나부터 옮겨 보세요.", "진열 선반 하나만 세워도 배경이 달라져요.",
                 "가로 4M × 세로 2.5M × 높이 2.3M"):
        assert line not in A, line
    assert "미리 알아두세요" not in [b["head"] for b in a["blocks"]]
    prep = " ".join(it["body"] for it in a["prep"]["items"])
    assert "마스킹테이프" in prep and "자연광" in prep
    notice = " ".join(it["body"] for it in a["notice"]["items"])
    assert "엘리베이터" in notice and "주차" in notice
    assert a["seo"]["title"] == "동양풍 스튜디오·블랙 호리존 A룸 | 코스프레 스튜디오 누비 스튜디오"
    assert "동양풍 스튜디오·블랙 호리존 A룸 | 코스프레 스튜디오 누비 스튜디오" in A


def test_firstvisit_and_cleanup_contract():
    assert "정해진 한 스팟이 아니라, 배치를 바꿔가며 나만의 컷을 만드시면 됩니다.<br><br>먼저 찍고 싶은 한 컷을 정하고, 그 뒤에 둘 것 하나부터 옮겨 보세요." in HUB
    assert 'id="selfSelect"' not in HUB
    assert "처음이세요? 막막하지 않게" not in HUB
    assert "처음 이용 안내" in HUB
    assert SELF not in HUB and "누비는 꾸민 만큼 사진이 달라지는 곳이에요." not in HUB


def test_faq_set_question_on_screen_and_jsonld():
    q = "배경을 바꿀 수 있나요?"
    assert re.search(r'<details id="faq-set"[^>]*><summary[^>]*>' + re.escape(q), HUB)
    assert '"name":"' + q + '"' in HUB
    assert 'id="faq-pax"' in HUB and 'id="faq-refund"' in HUB


def test_pc_header_b_booking_is_tracked_and_hidden_on_mobile():
    assert re.search(r'<a class="book-b btn line" id="book-side-b"[^>]*>B룸 예약</a>', HUB)
    assert "['book-b','end-b','book-mobile-b','book-side-b'].forEach(" in HUB, "B_URL·trackBook 배선"
    # 10/01 최종 확인에서 잡힘: book2 는 모바일에서 다시 보여서 320~390px 헤더가 55px 넘쳤다 → 전용 클래스를 920px 이하에서 숨긴다.
    assert "@media(max-width:920px){.book .book-b{display:none!important}}" in CSS, "920px 이하(모바일 포함) 헤더에는 없다"


def test_pc_hero_duplicate_gallery_button_hidden_hub_only():
    assert "body:not([data-room]) #hero-gallery{display:none!important}" in CSS
    assert 'id="hero-gallery"' in HUB, "id·계측은 그대로(숨김만)"


def test_a_booking_card_faq_links_and_b_untouched():
    for href, label in (("/#faq-refund", "취소·환불"), ("/#faq-pax", "인원"), ("/#allday", "단체·올데이권")):
        assert re.search(r'<a class="btn line" href="%s" style="min-height:44px[^"]*">%s</a>' % (re.escape(href), label), A)
    assert 'class="faqlinks"' not in B, "B룸 페이지에는 없다(faqLinks 는 A룸 데이터에만)"


def test_stat_tiles_and_countup_removed_from_hub():
    """2026-12-25 UI 정리: 히어로 아래 통계 타일과 카운트업 스크립트 제거."""
    assert '<section class="info"' not in HUB
    assert "data-count" not in HUB
    assert "function run(el)" not in HUB
