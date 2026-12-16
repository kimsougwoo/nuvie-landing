# -*- coding: utf-8 -*-
"""예약 달력 시각 문구가 사실과 맞아야 한다 (2026-12-09 개정).

이력: 09-27 «최종 확인» → «마지막 변경» → 10-02 확인 시각을 따로 두고 «마지막 확인».
12-16 루트 수리: Operations 가 확인 시각을 하루 1회 이상 발행하고, 화면 기준일·신선도는
**마지막 성공 확인 시각(availability_checked.json.checked)** 으로 판정한다. updated 는 마지막
데이터 변경 시각이라 변동 없는 날 오탐 경고를 냈다. 손님 문구는 «예약현황 기준» 유지.
"""
import pathlib

HTML = (pathlib.Path(__file__).resolve().parent / "index.html").read_text(encoding="utf-8")


def test_label_says_availability_basis_and_uses_checked():
    assert "'최종 확인 '" not in HTML
    assert "'마지막 변경 '" not in HTML
    assert "'마지막 확인 '" not in HTML
    assert "예약현황 기준" in HTML
    assert "var basis=(typeof checked==='string'&&checked)?checked:null;" in HTML
    assert "d.updated" not in HTML
