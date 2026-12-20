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


def test_labels_file_is_public_safe_and_current_construction_is_labelled():
    data = json.loads((ROOT / "availability_labels.json").read_text(encoding="utf-8"))
    blocks = data.get("blocks") or []
    assert any(r.get("room") == "B" and r.get("label") == "공사" for r in blocks)
    current = json.loads((ROOT / "availability.json").read_text(encoding="utf-8"))
    b_blocks = [e for e in current.get("events", []) if e.get("kind") == "block" and e.get("room") == "B"
                and "2026-12-21" <= str(e.get("date")) <= "2026-12-28"]
    assert len(b_blocks) == 8 and all(e.get("label") == "공사" for e in b_blocks), \
        "현재 공사 차단 이벤트에 공개 라벨 «공사»가 빠졌다"
    assert all("label" not in e for e in current.get("events", []) if e.get("kind") != "block"), \
        "예약 이벤트에 차단 라벨이 섞이면 안 된다"


def test_calendar_one_line_label_rendering_contract():
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    assert 'id="calSpecialNotice"' in html
    assert "specialRuns" in html
    # 2026-12-20 대표: 절대배치 오버레이 롤백 — 특수 차단은 달력 칸 «위» 한 줄 막대(calSpecialNotice)로만.
    assert "data-special-bar" not in html
    assert "position:absolute" not in html[html.index("function renderCal"):html.index("document.getElementById('calPrev')")]
    assert "if(e.kind==='block'&&e.label)return;" in html
    assert "(e.kind==='block'&&e.label)?(e.label+' · 예약 불가'+tail)" in html
    assert "calSpecialNoticeEl.appendChild(bar)" in html
    css = (ROOT / "styles.css").read_text(encoding="utf-8")
    assert "data-special-bar" not in css
