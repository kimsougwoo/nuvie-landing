# -*- coding: utf-8 -*-
"""LD-04 룸 상세페이지(a·b) 디자인 점검 회귀 시험."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent
A = (ROOT / "a.html").read_text(encoding="utf-8")
B = (ROOT / "b.html").read_text(encoding="utf-8")
CSS = (ROOT / "styles.css").read_text(encoding="utf-8")


def test_setup_rows_declare_margin():
    assert ";0 0 16px" not in A
    assert A.count("margin:0 0 16px") >= 3


def test_props_teaser_has_no_sec_inner_wrapper_and_uses_4px_chips():
    for html in (A, B):
        assert '<section id="props-teaser">' in html
        assert 'id="props-teaser"' in html and '<section class="sec" id="props-teaser"' not in html
        seg = html.split('id="props-teaser"', 1)[1].split("</section>", 1)[0]
        assert "border-radius:2px" not in seg
        assert "border-radius:4px" in seg
        assert 'margin:16px 0 0;font-size:13px;color:var(--dim)' in seg


def test_room_mobile_section_heading_and_sticky_booking_card_css():
    assert "body[data-room] .sechead > div{flex:1 1 0;min-width:0}" in CSS
    assert ".bookcard{max-height:calc(100vh - 92px);overflow-y:auto;overscroll-behavior:contain;scrollbar-width:thin}" in CSS
