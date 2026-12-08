# -*- coding: utf-8 -*-
"""로컬 트래픽 차단 가드 계약 (2026-12-08 대표 승인).

실측: Clarity 30일 목록에 127.0.0.1 페이지 방문 105회가 섞여 세션·죽은 클릭·예약 클릭
비율이 왜곡됐다. 실제 도메인 동작은 그대로 두고 로컬에서만 계측을 끊는다.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent
GUARD = ROOT / "analytics-guard.js"
TAG = '<script src="/analytics-guard.js"></script>'
MARKERS = ("clarity.ms", "connect.facebook.net", "wcs.naver.net", "googletagmanager.com")


def _pages():
    return [p for p in sorted(ROOT.glob("*.html"))
            if not p.name.startswith("naver")
            and "followup-audit" not in p.name and "phase0-e2e" not in p.name]


def test_guard_blocks_local_and_only_local():
    src = GUARD.read_text(encoding="utf-8")
    assert "__NUVIE_LOCAL__" in src
    for host in ("localhost", "127.0.0.1", "0.0.0.0", "file:"):
        assert host in src, host
    # 실제 도메인에서는 즉시 빠져나와야 한다(동작 불변).
    assert "if (!local) return;" in src
    for blocked in ("clarity", "facebook", "googletagmanager", "wcs"):
        assert blocked in src, blocked


def test_every_page_loads_guard_before_analytics():
    missing, ordered_wrong = [], []
    for page in _pages():
        html = page.read_text(encoding="utf-8")
        if TAG not in html:
            missing.append(page.name)
            continue
        guard_at = html.index(TAG)
        for marker in MARKERS:
            at = html.find(marker)
            if at >= 0 and at < guard_at:
                ordered_wrong.append(f"{page.name}:{marker}")
    assert not missing, f"가드 누락: {missing}"
    assert not ordered_wrong, f"가드보다 먼저 로드되는 계측: {ordered_wrong}"


def test_inline_gate_excludes_local_hosts():
    """게이트는 try 블록에서 다시 계산되므로 로컬 판정이 최종식에 들어가야 한다(12-08 수정)."""
    for name in ("index.html", "a.html", "b.html", "room.template.html"):
        html = (ROOT / name).read_text(encoding="utf-8")
        assert "var localHost = (location.hostname === 'localhost'" in html, name
        assert "internal = localHost || probe" in html, name
        assert 'window.__nvInternal = internal;' in html, name


def test_guard_is_shipped():
    ignore = (ROOT / ".vercelignore").read_text(encoding="utf-8")
    assert "analytics-guard" not in ignore, ".vercelignore 가 가드를 제외하면 배포 후 404"
