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
