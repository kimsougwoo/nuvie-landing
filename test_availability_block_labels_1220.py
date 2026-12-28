# -*- coding: utf-8 -*-
"""2026-12-20 대표: 공사 차단이 날짜마다 «B룸 00:00 - 24:00 (24H)»로 반복돼 보기 나쁨.

- 공개 안전 라벨 설정(availability_labels.json)으로 특수 차단에만 문구를 붙인다.
- 달력 칸은 이어지는 날의 문구를 숨기고(연속 색 막대), 특수 차단 구간은 한 줄 안내로 보여준다.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import build_availability as BA  # noqa: E402


def test_apply_block_labels_only_matches_configured_room_and_dates():
    events = [
        {"date": "2026-12-21", "start": 1.0, "end": 24.0, "room": "B", "kind": "block", "cont": "next"},
        {"date": "2026-12-25", "start": 0.0, "end": 24.0, "room": "B", "kind": "block", "cont": "both"},
        {"date": "2026-12-26", "start": 16.0, "end": 18.0, "room": "A", "kind": "booking"},
        {"date": "2026-12-29", "start": 0.0, "end": 24.0, "room": "B", "kind": "block"},
    ]
    rules = [{"room": "B", "from": "2026-12-21", "to": "2026-12-25", "label": "공사"}]
    out = BA.apply_block_labels(events, rules)
    assert out[0]["label"] == "공사" and out[1]["label"] == "공사"
    assert "label" not in out[2], "예약(booking)에는 차단 라벨을 붙이면 안 된다"
    assert "label" not in out[3], "설정 기간 밖 차단에는 라벨을 붙이면 안 된다"


def test_labels_file_is_public_safe_and_output_matches_rules():
    """날짜가 지나 공사 차단이 availability.json에서 빠져도 성립해야 한다.

    특정 날짜의 이벤트 개수를 기대하면 다음 날 테스트가 깨진다(2026-12-29 실패).
    설정 규칙 자체가 로드되는지와, 그 규칙이 (합성 이벤트·실제 공개 이벤트 모두에서)
    block에만 정확히 적용되는지를 확인한다.
    """
    data = json.loads((ROOT / "availability_labels.json").read_text(encoding="utf-8"))
    assert isinstance(data.get("blocks"), list) and data["blocks"], "공개 라벨 설정이 비어 있다"
    rules = BA.load_block_labels()
    assert rules, "공개 라벨 설정을 규칙으로 읽지 못했다"
    assert all(len(r["label"]) <= 20 for r in rules), "공개 라벨은 짧은 문구만 허용"

    r = rules[0]
    other_room = "A" if r["room"] == "B" else "B"
    synthetic = [
        {"date": r["from"], "start": 0.0, "end": 24.0, "room": r["room"], "kind": "block"},
        {"date": r["to"], "start": 0.0, "end": 24.0, "room": r["room"], "kind": "block"},
        {"date": r["from"], "start": 0.0, "end": 24.0, "room": other_room, "kind": "block"},
        {"date": r["from"], "start": 0.0, "end": 2.0, "room": r["room"], "kind": "booking"},
    ]
    BA.apply_block_labels(synthetic, rules)
    assert synthetic[0]["label"] == r["label"] and synthetic[1]["label"] == r["label"]
    assert "label" not in synthetic[2], "다른 룸 차단에 라벨이 붙으면 안 된다"
    assert "label" not in synthetic[3], "예약(booking)에는 차단 라벨을 붙이면 안 된다"

    current = json.loads((ROOT / "availability.json").read_text(encoding="utf-8"))
    for e in current.get("events", []):
        expected = None
        if e.get("kind") == "block":
            for rule in rules:
                if e.get("room") == rule["room"] and rule["from"] <= str(e.get("date") or "") <= rule["to"]:
                    expected = rule["label"]
                    break
        assert e.get("label") == expected, f"공개 availability 이벤트 라벨이 규칙과 다르다: {e}"


def test_calendar_one_line_label_rendering_contract():
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    assert 'id="calSpecialNotice"' in html
    assert "hideSpecialText" in html and "specialRuns" in html
    assert "specialBlock?' '+e.label" in html
    assert "(e.kind==='block'&&e.label)?(e.label+' · 예약 불가'+tail)" in html
    # 2026-12-20 후속: 칸 경계선에서 끊긴 «막대 여러 개»가 아니라 잇는 한 줄 막대(overflow visible + -8px).
    assert "cell.style.overflow='visible'" in html
    assert "ev.style.marginLeft='-8px'" in html and "ev.style.marginRight='-8px'" in html
    # 2026-12-20 대표: 절대배치 롤백 · 반투명이라 비치던 칸 경계선 제거 → 불투명 배경 + 경계선 위 레이어.
    assert "ev.style.position='relative'" in html and "ev.style.zIndex='2'" in html
    assert "position:absolute" not in html[html.index("function renderCal"):html.index("document.getElementById('calPrev')")]
    assert "26%, var(--bg))" in html and "26%, transparent)" not in html[html.index("if(specialBlock){"):html.index("ev.textContent=(hideSpecialText")]
