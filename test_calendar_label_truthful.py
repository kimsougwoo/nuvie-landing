# -*- coding: utf-8 -*-
"""예약 달력 시각 문구가 사실과 맞아야 한다 (2026-12-09 개정).

이력: 09-27 «최종 확인» → «마지막 변경» → 10-02 확인 시각을 따로 두고 «마지막 확인».
12-09(대표 지적 «예약현황 최신화가 안 된 것 같다»): 배포를 «예약 데이터가 바뀔 때만» 하도록 바꾸면서
확인 시각은 주기 갱신되지 않는다 → 화면이 보여 주는 값은 **마지막 데이터 변경(updated)** 이므로
문구도 «예약현황 기준» 이어야 사실이다. «확인» 이라고 쓰면 안 한 확인을 한 것처럼 보인다.
"""
import pathlib

HTML = (pathlib.Path(__file__).resolve().parent / "index.html").read_text(encoding="utf-8")


def test_label_says_availability_basis_and_uses_updated():
    assert "'최종 확인 '" not in HTML
    assert "'마지막 변경 '" not in HTML
    assert "'마지막 확인 '" not in HTML
    assert "예약현황 기준" in HTML
    assert "d.updated" in HTML or "d&&typeof d.updated" in HTML
