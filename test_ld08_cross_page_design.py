# -*- coding: utf-8 -*-
"""LD-08 전 페이지 교차 재점검 회귀 시험 — 공개 16페이지 공통 토큰."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PUBLIC_PAGES = (
    "index", "a", "b", "props", "background-setup",
    "black-horizon", "cosplay-room", "cosplay-studio", "dongyang-studio",
    "hanfu-studio", "price-guide", "self-photo-studio", "studio-rental",
    "white-cafe-studio", "privacy", "404",
)


def test_public_pages_load_shared_font_stylesheet():
    for key in PUBLIC_PAGES:
        html = (ROOT / f"{key}.html").read_text(encoding="utf-8")
        assert '/fonts.css' in html, key


def test_index_has_no_off_grid_40px_vertical_margin():
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    assert "margin:0 0 40px" not in html
    assert 'class="sechead" data-reveal style="margin-bottom:40px"' not in html


def test_buttons_inherit_brand_font():
    css = (ROOT / "styles.css").read_text(encoding="utf-8")
    assert "button{padding:0;font-family:inherit}" in css
