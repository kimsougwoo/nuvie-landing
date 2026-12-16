# -*- coding: utf-8 -*-
"""예약 달력 «확인 시각» 분리와 오래됨 경고 — 2026-12-16 루트 수리.

문제: 페이지가 availability.json.updated(마지막 데이터 변경 시각)로 신선도를 판정해,
      예약 변동이 없는 날 하루만 지나도 정상 데이터에 «하루 넘게 그대로입니다» 오탐 경고가 떴다.
결정(2026-12-16): 확인 시각은 availability_checked.json.checked. Operations 가 데이터 변경 시 함께,
      변동이 없어도 최소 하루 1회 확인 시각을 발행한다. 화면과 룸 페이지 빈 시간 라벨의 기준일·신선도는
      모두 checked 로 판정한다. 일일 발행 간격(24h)과 배포 지연을 흡수하도록 신선도 창은 26시간.
      손님 문구는 «예약현황 기준» (검증하지 않은 «확인» 표현 금지).
⚠️ 실 네트워크·git push 금지.
"""
import datetime
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_availability as BA  # noqa: E402

ROOT = Path(__file__).parent
TODAY = datetime.date.today()
FUT = (TODAY + datetime.timedelta(days=5)).isoformat()


def _ics(date_iso, s, e):
    d = date_iso.replace("-", "")
    return ("BEGIN:VCALENDAR\r\nBEGIN:VEVENT\r\n"
            f"DTSTART:{d}T{s:02d}0000\r\nDTEND:{d}T{e:02d}0000\r\nUID:u\r\nEND:VEVENT\r\nEND:VCALENDAR\r\n")


EV = {"date": FUT, "start": 10.0, "end": 12.0, "room": "A", "kind": "booking"}
ENV = {"ICAL_URL_HOURPLACE": "uA", "ICAL_URL_HOURPLACE_B": "uB", "ICAL_URL_BLOCK_A": "kA", "ICAL_URL_BLOCK_B": "kB"}


def _repo(events, checked_age_h=None):
    d = tempfile.mkdtemp(prefix="nuvie_checked_")
    with open(os.path.join(d, "availability.json"), "w", encoding="utf-8") as f:
        json.dump({"events": events, "busyDates": sorted({e["date"] for e in events}), "note": BA.NOTE}, f, ensure_ascii=False)
    if checked_age_h is not None:
        t = datetime.datetime.now() - datetime.timedelta(hours=checked_age_h)
        with open(os.path.join(d, BA.CHECKED_FILE), "w", encoding="utf-8") as f:
            json.dump({"checked": t.isoformat(timespec="minutes")}, f)
    return d


def _run(monkeypatch, repo, feed_a):
    monkeypatch.setattr(BA, "load_env", lambda *a, **k: dict(ENV))
    monkeypatch.setattr(BA, "fetch", lambda u: feed_a if u == "uA" else "BEGIN:VCALENDAR\r\nEND:VCALENDAR\r\n")
    monkeypatch.setattr(BA, "_alert_fetch_fail", lambda msg: None)
    monkeypatch.setattr(BA, "_update_history", lambda *a, **k: None)
    pushes = []
    monkeypatch.setattr(BA, "push_changes", lambda r, n: pushes.append(n) or True)
    monkeypatch.setattr(BA.subprocess, "run", lambda *a, **k: subprocess.CompletedProcess(a, 0, "", ""))
    BA.main(argv=["--push"], repo=repo)
    return pushes


def _checked(repo):
    p = os.path.join(repo, BA.CHECKED_FILE)
    return json.load(open(p, encoding="utf-8"))["checked"] if os.path.exists(p) else None


# ── backend ────────────────────────────────────────────────────
def test_checked_file_name_and_interval():
    assert BA.CHECKED_FILE == "availability_checked.json"
    assert BA.CHECKED_PUSH_EVERY_H == 3


def test_changed_events_write_checked_and_push(monkeypatch):
    repo = _repo([], checked_age_h=0.5)
    pushes = _run(monkeypatch, repo, _ics(FUT, 10, 12))
    assert pushes, "예약이 바뀌었는데 push 하지 않았다"
    assert _checked(repo) and _checked(repo) >= (datetime.datetime.now() - datetime.timedelta(minutes=5)).isoformat(timespec="minutes")


def test_unchanged_and_recent_check_does_nothing(monkeypatch):
    repo = _repo([EV], checked_age_h=1)
    before = _checked(repo)
    pushes = _run(monkeypatch, repo, _ics(FUT, 10, 12))
    assert pushes == [] and _checked(repo) == before


def test_unchanged_but_check_older_than_3h_pushes_checked_only(monkeypatch):
    repo = _repo([EV], checked_age_h=3.5)
    before_av = open(os.path.join(repo, "availability.json"), encoding="utf-8").read()
    pushes = _run(monkeypatch, repo, _ics(FUT, 10, 12))
    assert pushes, "3시간 넘게 확인 시각을 안 올렸는데 push 하지 않았다"
    assert open(os.path.join(repo, "availability.json"), encoding="utf-8").read() == before_av, "예약 파일은 그대로여야 한다"
    assert _checked(repo) > (datetime.datetime.now() - datetime.timedelta(minutes=5)).isoformat(timespec="minutes")


def test_missing_checked_file_is_due(monkeypatch):
    repo = _repo([EV], checked_age_h=None)
    pushes = _run(monkeypatch, repo, _ics(FUT, 10, 12))
    assert pushes and _checked(repo)


def test_total_fetch_failure_does_not_touch_checked(monkeypatch):
    repo = _repo([EV], checked_age_h=5)
    before = _checked(repo)
    monkeypatch.setattr(BA, "load_env", lambda *a, **k: dict(ENV))
    monkeypatch.setattr(BA, "fetch", lambda u: None)
    monkeypatch.setattr(BA, "_alert_fetch_fail", lambda msg: None)
    monkeypatch.setattr(BA, "_update_history", lambda *a, **k: None)
    monkeypatch.setattr(BA, "push_changes", lambda r, n: True)
    BA.main(argv=["--push"], repo=repo)
    assert _checked(repo) == before, "확인을 못 했는데 확인 시각을 올렸다(거짓 신선)"


def test_push_adds_checked_file_too():
    src = (ROOT / "build_availability.py").read_text(encoding="utf-8")
    body = src[src.index("def push_changes("):]
    body = body[:body.index("\ndef ", 1)]
    assert "CHECKED_FILE" in body


def test_dirty_check_ignores_checked_file():
    src = (ROOT / "build_availability.py").read_text(encoding="utf-8")
    body = src[src.index("def _worktree_dirty_besides_availability("):]
    body = body[:body.index("\ndef ", 1)]
    assert "CHECKED_FILE" in body


def test_checked_file_is_deployed():
    ignore = (ROOT / ".vercelignore").read_text(encoding="utf-8")
    assert "availability_checked.json" not in ignore and "*.json" not in ignore.split()


# ── front-end (node) ───────────────────────────────────────────
JS = (ROOT / "avail-label.js").read_text(encoding="utf-8")


def _js(expr):
    code = "var window={};var document=undefined;" + JS + "\nprocess.stdout.write(JSON.stringify(" + expr + "));"
    out = subprocess.run(["node", "-e", code], capture_output=True, text=True, encoding="utf-8", timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


def test_fresh_within_26h():
    """일일 checked 발행(24h) + 배포 지연을 흡수하는 26시간 창."""
    assert _js('window.nvAvailFresh("2026-10-02T09:00", Date.parse("2026-10-03T10:59:00+09:00"))') is True


def test_stale_after_26h():
    assert _js('window.nvAvailFresh("2026-10-02T09:00", Date.parse("2026-10-03T11:01:00+09:00"))') is False


def test_missing_or_bad_checked_is_stale():
    assert _js('window.nvAvailFresh(null, Date.parse("2026-10-02T10:00:00+09:00"))') is False
    assert _js('window.nvAvailFresh("garbage", Date.parse("2026-10-02T10:00:00+09:00"))') is False


def test_stale_hours_constant():
    assert re.search(r"STALE_H\s*=\s*26\b", JS)


def test_room_pages_check_freshness_before_labels():
    assert "availability_checked.json" in JS and "nvAvailFresh" in JS
    assert "var basis = (typeof checked === 'string' && checked) ? checked : null;" in JS
    assert "availability.updated" not in JS


HUB = (ROOT / "index.html").read_text(encoding="utf-8")


def test_hub_reads_checked_file_and_gates_labels():
    seg = HUB[HUB.index("function loadAvailability"):HUB.index("renderCal();              // 즉시 빈 달력")]
    assert "availability_checked.json" in seg
    assert "nvAvailFresh" in seg and "nvResetFreeLabels" in seg
    assert "var basis=(typeof checked==='string'&&checked)?checked:null;" in seg
    assert "d.updated" not in seg


def test_hub_label_says_availability_basis_not_check():
    """12-16: 기준일·신선도는 checked 를 쓰되, 손님 문구는 단순 «예약현황 기준» 유지."""
    assert "'마지막 변경 '" not in HUB
    assert "'마지막 확인 '" not in HUB
    assert "예약현황 기준" in HUB


def test_hub_shows_stale_warning_text():
    assert "예약현황이 하루 넘게" in HUB


def test_stale_warning_breaks_lines_instead_of_dot_joining():
    """랜딩 « · » 줄바꿈 규칙(대표 10-01): 문장을 잇는 «·»는 줄바꿈. 경고는 세 문장이라 줄로 나눈다."""
    seg = HUB[HUB.index("function setCheckedStatus"):HUB.index("function loadAvailability")]
    stale = seg[seg.index("예약현황이 하루 넘게"):]
    stale = stale[:stale.index(";")]
    assert " · " not in stale, "문장을 «·»로 이었다 — 줄바꿈 규칙 위반"
    assert "pre-line" in seg, "줄바꿈이 화면에 보이려면 white-space:pre-line 이 필요하다"
