# -*- coding: utf-8 -*-
"""2026-12-25 UI 감사 1차 수정 — 중첩 모달 차단, 로딩 스켈레톤, Clarity/GA4 dead click 대응."""
from pathlib import Path

ROOT = Path(__file__).parent
HUB = (ROOT / "index.html").read_text(encoding="utf-8")
SITE_JS = (ROOT / "site.js").read_text(encoding="utf-8")
LIGHTBOX_JS = (ROOT / "lightbox.js").read_text(encoding="utf-8")


def test_notice_popup_never_opens_over_another_dialog():
    assert "function otherDialogOpen()" in HUB
    assert "if(otherDialogOpen()){" in HUB
    assert "openPopup._retry=setTimeout" in HUB
    assert "setTimeout(openPopup,6000)" in HUB
    assert "window.__nvNoticeResume" in HUB
    assert "if(typeof window.__nvNoticeResume==='function') window.__nvNoticeResume();" in HUB


def test_lightbox_image_click_closes_overlay():
    assert "lbImg.addEventListener('click',closeLb);" in HUB
    assert "lbImg.addEventListener('click',closeLb);" in SITE_JS


def test_calendar_shows_matching_skeleton_until_availability_loads():
    assert 'id="calGrid" aria-busy="true"' in HUB
    assert HUB.count('class="cal-skel-cell"') >= 35
    assert "function renderSkeleton(){" in HUB
    assert "renderSkeleton();" in HUB
    assert "gridEl.setAttribute('aria-busy','false');" in HUB
    assert "renderCal();              // 즉시 빈 달력" not in HUB
    assert 'id="calLastUpdated" aria-live="polite" style="min-height:18px' in HUB
    assert 'id="calSpecialNotice" style="min-height:19px' in HUB


def test_home_lighting_info_is_a_real_link():
    assert HUB.count('<a class="roominfo-link" href="/props">') == 2
    assert ".roominfo-link{" in (ROOT / "styles.css").read_text(encoding="utf-8")


def test_setup_template_cards_are_keyboard_clickable_for_zoom():
    assert "function enhanceSetup()" in LIGHTBOX_JS
    assert "figure.setup-item" in LIGHTBOX_JS
    assert "fig.setAttribute('role', 'button')" in LIGHTBOX_JS
    assert "fig.addEventListener('keydown'" in LIGHTBOX_JS


def test_lightbox_does_not_stack_over_existing_button_images():
    assert "if (img.getAttribute('role') === 'button') return;" in LIGHTBOX_JS
    assert "img.closest('.gal') || img.closest('.mgal')" in LIGHTBOX_JS


def test_paid_equipment_thumbnails_are_zoomable_not_dead_clicks():
    assert 'data-zoom="1" style="cursor:zoom-in"' in (ROOT / "props.html").read_text(encoding="utf-8")
    assert 'data-zoom="1" style="cursor:zoom-in"' in (ROOT / "a.html").read_text(encoding="utf-8")


def test_stat_tiles_removed_from_hub_and_room_pages():
    for name in ("index.html", "a.html", "b.html"):
        html = (ROOT / name).read_text(encoding="utf-8")
        assert '<section class="info"' not in html, name
    assert "INFO_CELLS" not in HUB
    assert "render_info_cells" not in (ROOT / "build_rooms.py").read_text(encoding="utf-8")
    assert "{{INFO_CELLS}}" not in (ROOT / "room.template.html").read_text(encoding="utf-8")


def test_calendar_day_cells_are_keyboard_operable():
    assert "cell.setAttribute('role','button');" in HUB
    assert "cell.setAttribute('tabindex','0');" in HUB
    assert "cell.setAttribute('aria-label'," in HUB
    assert "calGridEl.addEventListener('keydown',function(ev){" in HUB
    assert "if(ev.key!=='Enter'&&ev.key!==' ')return;" in HUB


def test_fake_buttons_and_decoration_badges_removed():
    assert 'id="selfSelect"' not in HUB
    assert "처음이세요? 막막하지 않게" not in HUB
    assert 'role="button" tabindex="0" aria-expanded' not in HUB
    assert "function toggle(){var exp=h.getAttribute('aria-expanded')" not in HUB
    assert "A · B ROOMS · 후기" not in HUB
    assert 'class="roomcard-new"' not in HUB
    assert ".roomcard-new{" not in (ROOT / "styles.css").read_text(encoding="utf-8")


def test_redundant_help_copy_removed():
    assert "A룸과 B룸은 무드가 다릅니다." not in HUB
    assert "이미 누비에서 찍고 가신 분들의 후기예요." not in HUB.replace("\xa0", " ").replace("\u2060", "")
    assert "여기서 답을 못 찾으셨나요" not in HUB
    assert "촬영, NUVIE에서." not in HUB
    assert "예약\xa0현황(참고용)" not in HUB and "예약 현황(참고용)" not in HUB
    assert "아래" not in HUB or "버튼으로 바로 열 수도" not in HUB
    assert 'id="heroNote"' not in (ROOT / "props.html").read_text(encoding="utf-8")
    import json
    props = json.loads((ROOT / "props.json").read_text(encoding="utf-8"))
    for room in ("a", "b"):
        for row in props["paid"][room]:
            if row["name"] == "브이플랫" or "15C" in row["name"]:
                assert "benefit" not in row, row["name"]


def test_props_teaser_is_one_whole_link_not_small_view_link():
    a = (ROOT / "a.html").read_text(encoding="utf-8")
    b = (ROOT / "b.html").read_text(encoding="utf-8")
    assert "사진으로 전체 보기" not in a and "사진으로 전체 보기" not in b
    assert '<a href="/props#a"' in a and '<a href="/props#b"' in b
    assert "소품 전체 보기" in a and "소품 전체 보기" in b
