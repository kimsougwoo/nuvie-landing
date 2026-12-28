# -*- coding: utf-8 -*-
"""히어로 빈시간 배지 (2026-12-28 · rec_id=60a0db956b8a) — 예약 동선 구조 점검.

근거: 메인 방문 +16%인데 이동률 14.3%→9.3% — 데스크탑 첫 화면엔 달력(5447px 아래) 도착 전엔
실시간 빈 시간 신호가 없었다. 모바일은 스티키바가 커버.
① index.html .herobadges 안 숨김 배지 #heroAvailBadge — 기본 display:none, href=#availability
② avail-label.js nvApplyFreeLabels 가 채움 — 룸 중립(A·B 중 더 이른 쪽), 신선하면 inline-flex 노출
③ nvResetFreeLabels 가 숨김 복원 — 낡음·실패·재시도 경로 커버
④ hero_cta_click 배선 배열에 포함(«추가만», book_click 불변)
⑤ ≤640px CSS !important 숨김 — 스티키바가 같은 정보를 상시 노출
"""
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).parent
JS = (ROOT / "avail-label.js").read_text(encoding="utf-8")
HUB = (ROOT / "index.html").read_text(encoding="utf-8")
CSS = (ROOT / "styles.css").read_text(encoding="utf-8")


def _run(expr):
    code = "var window={};var document=undefined;" + JS + "\nprocess.stdout.write(JSON.stringify(" + expr + "));"
    out = subprocess.run(["node", "-e", code], capture_output=True, text=True, encoding="utf-8", timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


def ev(date, s, e, room="A", kind="booking"):
    return {"date": date, "start": s, "end": e, "room": room, "kind": kind}


def herobadges_block():
    start = HUB.index('<div class="herobadges"')
    end = HUB.index("</div>", start)
    return HUB[start:end]


def test_badge_is_hidden_link_into_availability_after_room_chips():
    block = herobadges_block()
    assert 'id="heroAvailBadge"' in block
    assert 'href="#availability"' in block
    assert "display:none" in block, "기본 숨김 — avail-label.js 가 신선할 때 노출"
    # 배치 = 요금 칩 → A룸 → B룸 → 빈시간 → 후기 칩 (읽는 순서 = 예약 퍼널)
    assert block.index("시간당 40,000원부터") < block.index('id="heroAvailBadge"')
    assert block.index("A룸 · 동양풍") < block.index('id="heroAvailBadge"')
    assert block.index("B룸 · 화이트 티타임 카페") < block.index('id="heroAvailBadge"')
    assert block.index('id="heroAvailBadge"') < block.index('id="heroReviewBadge"')


def test_apply_and_reset_both_reference_badge():
    apply_start = JS.index("w.nvApplyFreeLabels = function")
    reset_start = JS.index("w.nvResetFreeLabels = function")
    assert apply_start < reset_start
    assert "heroAvailBadge" in JS[apply_start:reset_start]
    assert "heroAvailBadge" in JS[reset_start:]


def test_applies_earlier_of_a_and_b_then_reset_restores_hidden():
    # 2026-12-28(월) 14:20 KST 고정 — A: 9~12·13~21(busy) → 오늘 21시 / B: 전부 빔 없음 → 오늘 15시.
    # 더 이른 쪽(B) = 오늘 15시. 리셋 → 숨김.
    code = r"""
Date.now = function(){ return Date.parse('2026-12-28T05:20:00Z'); };
function el(txt){var e={textContent:txt,attrs:{},dataset:{},children:[],cls:{},style:{},
  getAttribute:function(k){return this.attrs[k]===undefined?null:this.attrs[k]},
  setAttribute:function(k,v){this.attrs[k]=v},
  appendChild:function(c){this.children.push(c);this.textContent=(this.textContent||'')+c.textContent},
  removeAttribute:function(k){delete this.attrs[k]},
  classList:{toggle:function(){}}};
e.classList.toggle=function(c,on){e.cls[c]=!!on};return e;}
var hb=el('');
var document={createElement:function(){return {textContent:'',className:''}},
  getElementById:function(id){return id==='heroAvailBadge'?hb:el('x')},
  querySelectorAll:function(){return []}};
window.nvApplyFreeLabels([
  {date:'2026-12-28',start:9,end:12,room:'A'},
  {date:'2026-12-28',start:13,end:21,room:'A'}
]);
var applied=[hb.textContent,hb.attrs['aria-label'],hb.style.display];
window.nvResetFreeLabels();
process.stdout.write(JSON.stringify([applied,hb.style.display]));
"""
    full = "var window={};" + JS.replace("var document", "var _unused_document") + code
    out = subprocess.run(["node", "-e", full], capture_output=True, text=True, encoding="utf-8", timeout=30)
    assert out.returncode == 0, out.stderr
    applied, reset_display = json.loads(out.stdout)
    assert applied[0] == "빠른 빈 시간 · 오늘 15시"
    assert applied[1] == "가장 빠른 빈 시간 오늘 15시 — 예약 가능 시간 달력으로 이동"
    assert applied[2] == "inline-flex"
    assert reset_display == "none"


def test_no_slot_keeps_badge_hidden():
    # 14일 통째 차단 → 슬롯 없음 → 숨김 유지
    code = r"""
Date.now = function(){ return Date.parse('2026-12-28T05:20:00Z'); };
function el(txt){var e={textContent:txt,attrs:{},dataset:{},style:{},cls:{},
  getAttribute:function(){return null},setAttribute:function(k,v){this.attrs[k]=v},
  appendChild:function(c){this.textContent+=c.textContent},removeAttribute:function(){},
  classList:{toggle:function(){}}};return e;}
var hb=el('');
var document={createElement:function(){return {textContent:'',className:''}},
  getElementById:function(id){return id==='heroAvailBadge'?hb:el('x')},
  querySelectorAll:function(){return []}};
var busy=[];
for(var i=0;i<14;i++){var d=new Date(Date.now()+9*3600*1000);
  d.setUTCDate(d.getUTCDate()+i);busy.push({date:d.toISOString().slice(0,10),start:0,end:24,room:'A',kind:'block'});
  busy.push({date:d.toISOString().slice(0,10),start:0,end:24,room:'B',kind:'block'});}
window.nvApplyFreeLabels(busy);
process.stdout.write(JSON.stringify([hb.textContent,hb.style.display]));
"""
    full = "var window={};" + JS.replace("var document", "var _unused_document") + code
    out = subprocess.run(["node", "-e", full], capture_output=True, text=True, encoding="utf-8", timeout=30)
    assert out.returncode == 0, out.stderr
    text, display = json.loads(out.stdout)
    assert text == ""
    assert display == "none"


def test_first_free_and_text_behaviour():
    # 14:20 KST 평일 → 오늘 15시 (다음 정각부터, 9~21시 창)
    assert _run("window.nvFreeText(window.nvFirstFree([], Date.parse('2026-12-28T05:20:00Z'), 'A'))") == "오늘 15시"
    # 23:30 KST → 자정 cross: 오늘은 마지막 시작 21시 초과 → 내일 9시
    assert _run("window.nvFreeText(window.nvFirstFree([], Date.parse('2026-12-28T14:30:00Z'), 'A'))") == "내일 9시"
    # 2시간 간격: 10시 KST, 11~12·13~18(busy) → 1시간 갭은 스킵 → 18시
    busy = [ev("2026-12-28", 11, 12), ev("2026-12-28", 13, 18)]
    assert _run("window.nvFirstFree(" + json.dumps(busy) + ", Date.parse('2026-12-28T01:00:00Z'), 'A')")["hour"] == 18
    # 23:00 KST 월요일, 화요일 종일 차단 → 12/30(수) 9시 (요일 표기)
    busy2 = [ev("2026-12-29", 0, 24, kind="block")]
    assert _run("window.nvFreeText(window.nvFirstFree(" + json.dumps(busy2) + ", Date.parse('2026-12-28T14:00:00Z'), 'A'))") == "12/30(수) 9시"


def test_wired_in_hub_freshness_branch_and_tracking():
    assert "['hero-rooms','hero-gallery','hero-book','heroAvailBadge']" in HUB, "hero_cta_click «추가만»"
    body = HUB[HUB.index("function loadAvailability"):]
    assert "window.nvApplyFreeLabels(d.events)" in body, "신선 분기가 nvApplyFreeLabels 호출"
    assert "window.nvResetFreeLabels" in body, "낡음·실패·재시도 경로 리셋 호출 존재"
    assert "['book-side','book-a','end-a','book-mobile']" in HUB, "book_click 배선 불변"


def test_mobile_hidden_by_css_with_important():
    assert CSS.count("#heroAvailBadge{display:none!important}") == 1, "인라인 style이 CSS를 이기므로 !important 필수"
    # ≤640px 블록 안에서 선언 — 스티키바 표시 규칙(423행 부근)과 같은 뷰포트 스코프
    mobile_pos = [m.start() for m in re.finditer(r"@media\(max-width:640px\)", CSS)]
    rule_pos = CSS.index("#heroAvailBadge{display:none!important}")
    assert any(p < rule_pos for p in mobile_pos), "모바일 미디어쿼리 뒤에 위치"