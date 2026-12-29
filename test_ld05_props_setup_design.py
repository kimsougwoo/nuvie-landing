# -*- coding: utf-8 -*-
"""LD-05 소품·배경연출 페이지 디자인 점검 회귀 계약.

2026-12-29 실측 위반을 다시 만들지 않는다.
  1) 641~860px에서 props 탭 바 좌우 40px가 본문 거터 24px와 16px 어긋남
  2) 데스크탑 무료 장비 그리드 간격(24)과 카테고리 그룹 간격(24)이 같아 계층이 사라짐
  3) props/setup 푸터 위 여백 40px(토큰 밖) + nv-privacy 좌우 8px 패딩 때문에 링크 글자 끝이 본문 선과 어긋남
  4) setup 이용 안내 문단 사이 간격 0으로 가격·설치·예약 기준이 한 덩어리로 붙음
  5) .props-note 중복 정의의 margin-top:12px가 유료/무료 장비 머리 행 간격을 밀어냄
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def _read(name):
    return (ROOT / name).read_text(encoding="utf-8")


def test_props_tabs_align_with_content_gutter_at_tablet():
    css = _read("props.css")
    rule = "@media(max-width:860px){.roomtabs.props-tabs{padding-left:24px;padding-right:24px}}"
    assert rule in css
    assert "@media(max-width:860px){.props-wrap{padding:0 24px}}" in css
    # 640 이하 16px 규칙이 뒤에서 덮는다
    assert css.index(rule) < css.index(".roomtabs.props-tabs{gap:24px;padding-left:16px;padding-right:16px}")


def test_props_equipment_group_gap_is_larger_than_grid_gap():
    css = _read("props.css")
    assert ".props-eq-grid{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:24px}" in css
    assert ".props-eq-group + .props-eq-group{margin-top:32px}" in css


def test_props_and_setup_footers_use_token_padding_and_aligned_link_edges():
    for name in ("props.html", "background-setup.html"):
        html = _read(name)
        assert 'style="padding-top:32px;padding-bottom:48px;border-top:1px solid var(--line)"' in html
        assert "padding-top:40px" not in html
    setup_html = _read("background-setup.html")
    assert 'class="setup-footer-links"' in setup_html
    css = _read("props.css")
    assert ".props-footer-links,.setup-footer-links{display:flex;gap:16px;flex-wrap:wrap}" in css
    mobile_rule = css[css.index("@media(max-width:640px){\n  /* 모바일 .nv-privacy"):]
    assert ".props-footer-links,.setup-footer-links{margin-left:-8px;margin-right:-8px}" in mobile_rule


def test_setup_guide_copy_paragraph_rhythm_and_no_duplicate_props_note():
    css = _read("props.css")
    assert ".setup-guide-copy .setup-install{margin:16px 0 0;color:var(--ink);font-weight:600}" in css
    assert ".setup-guide-copy .setup-install + p{margin-top:16px}" in css
    assert css.count(".props-note{") == 1
    assert ".props-note{font-size:12.5px;color:var(--dim)}" in css
