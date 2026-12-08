# -*- coding: utf-8 -*-
"""죽은 클릭 계측 계약 (2026-12-08 대표 승인).

Clarity 는 «죽은 클릭 비율»만 주고 요소명은 준다 하지 않는다(캔버스 렌더).
링크·버튼이 아닌 요소를 누른 경우를 직접 1회 기록해 요소를 특정한다.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SCRIPT = ROOT / "deadclick.js"
TAG = '<script src="/deadclick.js" defer></script>'


def test_script_ignores_interactive_and_local():
    src = SCRIPT.read_text(encoding="utf-8")
    for token in ("a,button", 'role="button"', "contenteditable", "[onclick]"):
        assert token in src, token
    assert "window.__NUVIE_LOCAL__" in src, "로컬에서는 기록하지 않아야 한다"
    assert "sessionStorage" in src, "세션당 1회 중복 방지가 없다"


def test_event_is_new_and_does_not_touch_book_click():
    src = SCRIPT.read_text(encoding="utf-8")
    assert "'ux_dead_click'" in src
    assert "book_click" not in src, "광고 판정 지표(book_click)는 건드리지 않는다"


def test_pages_load_probe():
    missing = []
    for page in sorted(ROOT.glob("*.html")):
        if page.name.startswith("naver"):
            continue
        html = page.read_text(encoding="utf-8")
        if TAG not in html:
            missing.append(page.name)
    assert not missing, f"계측 누락: {missing}"


def test_probe_is_shipped():
    ignore = (ROOT / ".vercelignore").read_text(encoding="utf-8")
    assert "deadclick" not in ignore
