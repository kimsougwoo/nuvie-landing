# -*- coding: utf-8 -*-
"""예약현황 커밋 메시지 숫자는 note 의 분류(kind=booking 예약 / kind=block 차단)와 같아야 한다."""
from pathlib import Path

import build_availability as BA

ROOT = Path(__file__).parent


def test_commit_summary_matches_note_kind_classification():
    events = [
        {"date": "2026-12-30", "room": "A", "kind": "booking"},
        {"date": "2026-12-30", "room": "B"},
        {"date": "2026-12-31", "room": "A", "kind": "block"},
        {"date": "2027-01-01", "room": "A", "kind": "block"},
    ]
    tail, bookings, blocks = BA.commit_summary(events)
    assert (bookings, blocks) == (2, 2)
    assert tail == "예약 2건 · 차단 2건"
    assert "kind=booking 예약" in BA.NOTE and "kind=block" in BA.NOTE


def test_commit_summary_booking_only_has_no_block_suffix():
    tail, bookings, blocks = BA.commit_summary([{"kind": "booking"}])
    assert (tail, bookings, blocks) == ("예약 1건", 1, 0)


def test_push_commit_message_uses_block_count_param():
    src = (ROOT / "build_availability.py").read_text(encoding="utf-8")
    body = src[src.index("def push_changes("):]
    body = body[:body.index("\ndef ", 1)]
    assert "n_blocks" in body and "차단 {n_blocks}건" in body
    main_body = src[src.index("    summary_tail, booking_count, block_count = commit_summary(events)"):]
    assert "push_changes(repo, booking_count, block_count)" in main_body
