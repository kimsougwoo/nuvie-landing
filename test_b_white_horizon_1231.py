# -*- coding: utf-8 -*-
"""B룸 화이트호리존(2027-01-02 완공 예정 · 가로 4.0m × 세로 2.8m × 높이 2.5m) 정본·표면 정합.

정본 = rooms.json B룸 whiteHorizon. 완료 전에는 «예정» 표기를 유지한다(status=scheduled).
"""
import json
import re
from pathlib import Path

import build_rooms as B

ROOT = Path(__file__).resolve().parent


def _read(name):
    return (ROOT / name).read_text(encoding="utf-8")


def _b():
    spec = json.loads(_read("rooms.json"))
    return next(r for r in spec["rooms"] if r["slug"] == "b")


def test_rooms_json_white_horizon_canon():
    wh = _b()["whiteHorizon"]
    assert wh == {
        "name": "화이트 호리존",
        "status": "scheduled",
        "expectedCompletion": "2027-01-02",
        "size": "가로 4.0m × 세로 2.8m × 높이 2.5m",
    }
    assert B.white_horizon_when(wh) == "2027년 1월 2일 완공 예정"
    assert B.white_horizon_when({**wh, "status": "completed"}) == "2027년 1월 2일 완공"


def test_b_page_visible_copy_and_jsonld():
    wh = _b()["whiteHorizon"]
    html = _read("b.html")
    plain = html.replace("\u00a0", " ").replace("\u2060", "")
    assert f'{wh["name"]} (2027년 1월 2일 완공 예정)' in plain
    assert f'{wh["size"]}의 화이트 호리존이 B룸에 추가될 예정입니다.' in plain
    assert "완공 전까지는 지금의 화이트 티타임 카페로 운영합니다." in plain
    blocks = re.findall(r'<script type="application/ld\+json">\s*(.*?)\s*</script>', html, re.S)
    service = next(json.loads(b) for b in blocks if json.loads(b).get("@type") == "Service")
    props = {(p["name"], p["value"]) for p in service["additionalProperty"]}
    assert ("화이트 호리존 (2027년 1월 2일 완공 예정)", wh["size"]) in props


def test_hub_llms_and_white_cafe_page_follow_canon():
    wh = _b()["whiteHorizon"]
    hub = _read("index.html").replace("\u00a0", " ").replace("\u2060", "")
    assert "화이트 호리존 · 2027년 1월 2일 완공 예정<br>" + wh["size"] in hub
    llms = _read("llms.txt")
    assert f'화이트 호리존({wh["size"]}) 2027년 1월 2일 완공 예정' in llms
    page = _read("white-cafe-studio.html")
    assert "화이트 호리존 (2027년 1월 2일 완공 예정)" in page and wh["size"] in page
    seo = json.loads(_read("seo_pages.json"))
    wpage = next(p for p in seo["pages"] if p["slug"] == "white-cafe-studio")
    assert ["화이트 호리존 (2027년 1월 2일 완공 예정)", wh["size"]] in wpage["facts"]
    assert any(b["h2"] == "화이트 호리존 (2027년 1월 2일 완공 예정)" for b in wpage["blocks"])
