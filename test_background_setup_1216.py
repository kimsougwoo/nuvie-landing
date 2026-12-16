# -*- coding: utf-8 -*-
"""배경 세팅은 비치 소품 하위 탭이 아니라 최상단 탭의 독립 페이지(/background-setup)다."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def _read(name):
    return (ROOT / name).read_text(encoding="utf-8")


def test_props_page_has_only_a_and_b_room_tabs():
    html = _read("props.html")
    assert html.count('role="tab"') == 2
    assert 'id="tab-setup"' not in html
    assert 'id="panel-setup"' not in html
    assert "/background-setup" in html  # 상단 내비게이션에서 독립 페이지로 이동


def test_background_setup_is_top_level_page_with_selected_examples():
    html = _read("background-setup.html")
    assert '<link rel="canonical" href="https://www.nuviestudio.com/background-setup">' in html
    assert '<script src="/analytics-guard.js"></script>' in html
    assert html.count('class="setup-card') == 7
    for src in ("/img/setup/cherry.jpg", "/img/setup/moon.jpg",
                "/img/setup/dowon.jpg", "/img/setup/white-bamboo.jpg",
                "/img/setup/pastel-fan.jpg", "/img/galA-1001-7-wide.jpg",
                "/img/aset-1001-3.jpg"):
        assert f'src="{src}"' in html, src
        assert (ROOT / src.lstrip("/")).exists(), src


def test_top_navigation_and_sitemap_include_background_setup():
    for name in ("index.html", "a.html", "b.html", "props.html", "background-setup.html",
                 "room.template.html", "seo.template.html"):
        assert 'href="/background-setup"' in _read(name), name
    assert "https://www.nuviestudio.com/background-setup" in _read("sitemap.xml")
