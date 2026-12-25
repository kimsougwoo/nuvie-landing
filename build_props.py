# -*- coding: utf-8 -*-
"""비치 소품 페이지 — 2026-11-25 (허브 제거 · 룸 탭 전환형).

/props 한 장. 탭으로 A룸 ↔ B룸을 바꾸며 **한 번에 한 룸만** 보인다(섞임 0).
  · A룸 탭 = 장비(A) + A 소품 + 원단(A 전용, 재질별)
  · B룸 탭 = 장비(B) + B 소품
  · 딥링크 /props#a · /props#b
데이터 = props.json / 사진 = img/props/<id>.jpg (없으면 임시 칩)
"""
import html as _html
import io
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "props.json")
PHOTO_DIR = os.path.join(HERE, "img", "props")

HEAD = """<!DOCTYPE html>
<html lang="ko">
<head>
<script src="/analytics-guard.js"></script>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#0B0B0C">
<title>비치 소품 · 조명·가구·원단 — 누비 스튜디오</title>
<meta name="description" content="A룸(동양풍·블랙 호리존)과 B룸(화이트 티타임 카페)에 비치된 조명·가구·소품·원단 목록. 룸을 골라 그 룸의 소품만 확인하세요.">
<link rel="canonical" href="https://www.nuviestudio.com/props">
<meta name="robots" content="index,follow">
<meta property="og:type" content="website">
<meta property="og:site_name" content="누비 스튜디오 NUVIE STUDIO">
<meta property="og:title" content="비치 소품 — 누비 스튜디오">
<meta property="og:description" content="A룸·B룸에 비치된 조명·가구·소품·원단 목록. 룸별로 확인하세요.">
<meta property="og:url" content="https://www.nuviestudio.com/props">
<meta property="og:image" content="https://www.nuviestudio.com/img/props-fabric.jpg">
<meta property="og:locale" content="ko_KR">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="stylesheet" href="/fonts.css">
<link rel="stylesheet" href="/styles.css">
<link rel="stylesheet" href="/props.css">
<!-- 계측 3태그 (GA4 · Clarity · Meta Pixel) — 내부 트래픽 게이트를 통과할 때만 로드한다.
     🔴 2026-08-04 신설 사유(GA4 실측): 주간 (direct) 26세션 = 전체의 19% 인데 그중 **81%가
        재방문**이고 랜딩 URL 에 `/index.html`·`/?v=live` 가 섞여 있었다 — 대표와 내가 라이브를
        확인하며 만든 **우리 자신의 트래픽**이다. 그래서 (direct) 만 전환율 3.4% 로 유독 낮았다.
        광고 재개 조건에 「판정 계기 GA4 고정」이 있으므로 오염을 지금 끊는다.
     ⚠️ **이벤트 정의·이름·파라미터는 하나도 안 바꿨다**(book_click 등 광고 파일럿 판독 지표).
        바뀐 건 «태그를 로드할지» 뿐이다.
     ⚠️ 태그보다 먼저 실행돼야 하므로 head 인라인이어야 한다(외부 파일은 늦다).
        같은 블록이 room.template.html 에도 있다 — 테스트가 둘의 동기화를 검사한다.
     사용법: 내 기기에서 한 번 `?nvdev=1` 로 열면 이후 계속 제외된다. 해제는 `?nvdev=0`. -->
<script>
(function(){
  var localHost = (location.hostname === 'localhost' || location.hostname === '127.0.0.1' || location.hostname === '0.0.0.0' || location.protocol === 'file:');
  var internal = localHost;
  try {
    var q = new URLSearchParams(location.search);
    if (q.has('nvdev')) {
      if (q.get('nvdev') === '0') localStorage.removeItem('nv_internal');
      else localStorage.setItem('nv_internal', '1');
    }
    // 캐시 우회 파라미터는 우리가 배포 확인할 때만 쓴다 — 일반 방문자 URL 에는 붙지 않는다.
    var probe = q.has('v') || q.has('nocache') || q.has('nvdev');
    internal = localHost || probe || localStorage.getItem('nv_internal') === '1';
  } catch (e) { internal = false; }   // localStorage 차단 환경 → 정상 계측(기본값 안전)
  window.__nvInternal = internal;

  if (internal) {
    // 호출부는 전부 `if (window.gtag)` 식으로 감싸져 있다 → no-op 스텁이면 조용히 지나간다.
    window.gtag = function(){}; window.clarity = function(){}; window.fbq = function(){};
    return;
  }

  // ── GA4 ──
  var s = document.createElement('script'); s.async = 1;
  s.src = 'https://www.googletagmanager.com/gtag/js?id=G-53WEQ1DGXG';
  document.head.appendChild(s);
  window.dataLayer = window.dataLayer || [];
  window.gtag = function(){ dataLayer.push(arguments); };
  gtag('js', new Date());
  gtag('config', 'G-53WEQ1DGXG');

  // ── Microsoft Clarity (활성 2026-07-07) ──
  (function(c,l,a,r,i,t,y){
    c[a]=c[a]||function(){(c[a].q=c[a].q||[]).push(arguments)};
    t=l.createElement(r);t.async=1;t.src="https://www.clarity.ms/tag/"+i;
    y=l.getElementsByTagName(r)[0];y.parentNode.insertBefore(t,y);
  })(window, document, "clarity", "script", "xirlm057uy");

  // ── Meta Pixel (활성 2026-07-07) ──
  !function(f,b,e,v,n,t,s)
  {if(f.fbq)return;n=f.fbq=function(){n.callMethod?
  n.callMethod.apply(n,arguments):n.queue.push(arguments)};
  if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';
  n.queue=[];t=b.createElement(e);t.async=!0;
  t.src=v;s=b.getElementsByTagName(e)[0];
  s.parentNode.insertBefore(t,s)}(window, document,'script',
  'https://connect.facebook.net/en_US/fbevents.js');
  fbq('init', '1062603212821765');
  fbq('track', 'PageView');
})();
</script>
</head>
<body data-theme="dark" data-room="props">
<div id="root">

  <aside class="side">
    <div class="sidetop" style="display:flex;align-items:flex-start;justify-content:space-between;gap:10px">
      <a href="/" style="text-decoration:none;display:block">
        <div style="font-family:var(--label-font);font-weight:700;font-size:25px;letter-spacing:.16em;color:var(--ink);line-height:1">NUVIE</div>
        <div class="brandsub" style="font-size:12px;letter-spacing:.02em;color:var(--accent);margin-top:6px;white-space:nowrap">누비 스튜디오</div>
      </a>
      <button id="themeBtn" aria-label="테마 전환" style="width:34px;height:34px;flex:none;border:1px solid var(--line);background:transparent;color:var(--dim);border-radius:3px;cursor:pointer;font-size:15px;display:inline-flex;align-items:center;justify-content:center">☾</button>
    </div>
    <div class="sidetag" style="color:var(--dim);font-size:12.5px;margin-top:14px;line-height:1.7">비치 소품 · 룸별<br>서울 강서구 · 까치산</div>
    <div class="siderule" style="height:1px;background:var(--line);margin:24px 0"></div>
    <nav class="sidenav" style="display:flex;flex-direction:column;gap:1px">
      <a href="/#rooms" class="nav"><span class="no">01</span> 룸 · 요금</a>
      <a href="/#availability" class="nav"><span class="no">02</span> 빈 시간</a>
      <a href="/a" class="nav"><span class="no">03</span> A룸 상세</a>
      <a href="/b" class="nav"><span class="no">04</span> B룸 상세</a>
      <a href="/props" class="nav active"><span class="no">05</span> 비치 소품</a>
      <a href="/background-setup" class="nav"><span class="no">06</span> 배경 세팅</a>
    </nav>
    <div class="book" style="margin-top:24px;display:flex;flex-direction:column;gap:9px">
      <a class="btn" href="/#availability" style="width:100%">빈 시간 보기</a>
      <a class="book2 btn line" href="/#rooms" style="width:100%">룸 · 요금</a>
    </div>
  </aside>

  <main class="props-main">
    <noscript><style>.panel{display:block!important}.panel+.panel{border-top:1px solid var(--line);margin-top:40px}.roomtabs{display:none}</style></noscript>
    <nav class="roomtabs props-tabs" role="tablist" aria-label="룸 선택">
      <a class="rt props-tab on" role="tab" id="tab-a" aria-controls="panel-a" aria-selected="true" href="#a" data-room="a">
        <span class="props-tab-main"><span class="props-tab-name">A룸 소품</span><b>13</b></span>
        <span class="props-tab-desc">동양풍 · 블랙 호리존</span>
      </a>
      <a class="rt props-tab" role="tab" id="tab-b" aria-controls="panel-b" aria-selected="false" href="#b" data-room="b">
        <span class="props-tab-main"><span class="props-tab-name">B룸 소품</span><b>20</b></span>
        <span class="props-tab-desc">화이트 티타임 카페</span>
      </a>
    </nav>

    <header class="props-hero">
      <div class="props-wrap props-hero-grid">
        <div class="props-hero-copy">
          <p class="props-crumb"><a href="/">누비 스튜디오</a><span aria-hidden="true">/</span>비치 소품</p>
          <h1 id="heroTitle">A룸 소품</h1>
          <p class="props-lead" id="heroLead">어떻게 입고 꾸밀지 고민하는 시간이 줄도록, 배경과 소품을 미리 갖춰 두었습니다. 동양존과 블랙 호리존에서 쓰는 소품과 장비만 모았습니다.</p>
          <p class="props-note" id="heroNote">A룸·B룸 비치 소품·장비·원단 안내 — 룸을 골라 확인하세요.</p>
          <p class="props-caveat" id="heroCaveat"><b>비치 품목과 수량은 촬영·세팅 상황에 따라 조금씩 달라질 수 있어요.</b> 꼭 필요한 소품은 예약 전에 아워플레이스 메시지로 확인해 주세요.</p>
        </div>
        <figure class="props-hero-photo">
          <img id="heroImg" src="/img/hero.jpg" width="1600" height="1200" alt="누비 스튜디오 A룸 동양풍 블랙 호리존 세트" fetchpriority="high">
        </figure>
      </div>
    </header>
"""

FOOT = """    <footer class="sec" style="padding-top:40px;padding-bottom:48px;border-top:1px solid var(--line)">
      <div class="props-wrap props-footer-row">
        <div>서울 강서구 까치산역 도보 10분<br>예약: 아워플레이스<br>문의: 전화 070-8211-1103(10:00~19:00) · 아워플레이스 메시지</div>
        <div class="props-footer-links">
          <a class="nv-privacy" href="/dongyang-studio" style="color:var(--dim);text-decoration:none">동양풍</a>
          <a class="nv-privacy" href="/black-horizon" style="color:var(--dim);text-decoration:none">블랙 호리존</a>
          <a class="nv-privacy" href="/cosplay-room" style="color:var(--dim);text-decoration:none">코스프레룸</a>
          <a class="nv-privacy" href="/cosplay-studio" style="color:var(--dim);text-decoration:none">코스프레 스튜디오</a>
          <a class="nv-privacy" href="/white-cafe-studio" style="color:var(--dim);text-decoration:none">화이트 카페</a>
          <a class="nv-privacy" href="/price-guide" style="color:var(--dim);text-decoration:none">요금·예약</a>
          <a class="nv-privacy" href="/" style="color:var(--dim);text-decoration:none">누비 스튜디오 홈</a>
          <a class="nv-privacy" href="/privacy" style="color:var(--dim);text-decoration:none">개인정보처리방침</a>
        </div>
      </div>
    </footer>
  </main>
</div>
<script>
(function () {
  var btn = document.getElementById('themeBtn');
  if (btn) {
    function setTheme(t) {
      document.body.setAttribute('data-theme', t);
      btn.textContent = (t === 'dark' ? '☀' : '☾');
      btn.setAttribute('aria-label', t === 'dark' ? '라이트 모드로 전환' : '다크 모드로 전환');
      var meta = document.querySelector('meta[name="theme-color"]');
      if (meta) meta.setAttribute('content', t === 'light' ? '#FFFFFF' : '#0B0B0C');
    }
    setTheme(document.body.getAttribute('data-theme') || 'dark');
    btn.addEventListener('click', function () {
      setTheme(document.body.getAttribute('data-theme') === 'dark' ? 'light' : 'dark');
    });
  }

  var NOTE_AB = 'A룸·B룸 비치 소품·장비·원단 안내 — 룸을 골라 확인하세요.';
  var CAVEAT_AB = '<b>비치 품목과 수량은 촬영·세팅 상황에 따라 조금씩 달라질 수 있어요.</b> 꼭 필요한 소품은 예약 전에 아워플레이스 메시지로 확인해 주세요.';
  var ROOM = {
    a: { img: '/img/hero.jpg', alt: '누비 스튜디오 A룸 동양풍 블랙 호리존 세트',
         title: 'A룸 소품', lead: '어떻게 입고 꾸밀지 고민하는 시간이 줄도록, 배경과 소품을 미리 갖춰 두었습니다. 동양존과 블랙 호리존에서 쓰는 소품과 장비만 모았습니다.',
         note: NOTE_AB, caveat: CAVEAT_AB },
    b: { img: '/img/galB-1003-1.jpg', alt: 'B룸 화이트 티타임 카페',
         title: 'B룸 소품', lead: '어떻게 입고 꾸밀지 고민하는 시간이 줄도록, 배경과 소품을 미리 갖춰 두었습니다. 화이트 티타임 카페에서 쓰는 소품과 장비만 모았습니다.',
         note: NOTE_AB, caveat: CAVEAT_AB }
  };
  var ROOM_ORDER = ['a', 'b'];

  function show(room, push) {
    if (!ROOM[room]) room = 'a';
    ROOM_ORDER.forEach(function (r) {
      var tab = document.getElementById('tab-' + r);
      var panel = document.getElementById('panel-' + r);
      var on = (r === room);
      tab.setAttribute('aria-selected', on ? 'true' : 'false');
      tab.classList.toggle('on', on);
      panel.hidden = !on;
    });
    var img = document.getElementById('heroImg');
    img.src = ROOM[room].img;
    img.alt = ROOM[room].alt;
    document.getElementById('heroTitle').textContent = ROOM[room].title;
    document.getElementById('heroLead').textContent = ROOM[room].lead;
    document.getElementById('heroNote').textContent = ROOM[room].note;
    document.getElementById('heroCaveat').innerHTML = ROOM[room].caveat;
    if (push && location.hash !== '#' + room) location.hash = '#' + room;
  }

  Array.prototype.forEach.call(document.querySelectorAll('.rt'), function (tab) {
    tab.addEventListener('click', function (e) {
      e.preventDefault();
      show(tab.dataset.room, true);
      window.scrollTo({ top: 0, behavior: 'auto' });
    });
    tab.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') {
        var at = ROOM_ORDER.indexOf(tab.dataset.room);
        if (at < 0) return;
        var step = e.key === 'ArrowRight' ? 1 : -1;
        var next = ROOM_ORDER[(at + step + ROOM_ORDER.length) % ROOM_ORDER.length];
        show(next, true);
        document.getElementById('tab-' + next).focus();
      }
    });
  });

  window.addEventListener('hashchange', function () {
    var r = location.hash.replace('#', '');
    if (ROOM_ORDER.indexOf(r) >= 0) show(r, false);
  });
  show(location.hash.replace('#', '') || 'a', false);
})();
</script>
<script>
(function () {
  // 2026-12-12 대표: 상단 A/B룸 탭이 스크롤해도 따라오게 한다.
  // 상단 바(.side)는 sticky top:0 이고 높이가 화면 폭에 따라 달라진다 → 실제 높이를 CSS 변수로 넘긴다.
  var side = document.querySelector('.side');
  function syncSideHeight() {
    if (!side) return;
    document.documentElement.style.setProperty('--sideh', side.offsetHeight + 'px');
  }
  syncSideHeight();
  window.addEventListener('resize', syncSideHeight);
  window.addEventListener('load', syncSideHeight);
})();
</script>
<script src="/na-conversion.js" defer></script>
<script src="/deadclick.js" defer></script>
<script src="/lightbox.js" defer></script>
</body>
</html>
"""


def load():
    with io.open(DATA, encoding="utf-8") as f:
        return json.load(f)


def photo_for(pid):
    for ext in ("jpg", "jpeg", "png", "webp"):
        if os.path.exists(os.path.join(PHOTO_DIR, pid + "." + ext)):
            return "/img/props/%s.%s" % (pid, ext)
    return None


def esc(s):
    return _html.escape(s or "", quote=True)


def render_props_index(items, cols):
    """사진 없는 소품 — 타이포 인덱스(헤어라인 행). 이름·sub 전부 표시."""
    out = ['            <ul class="props-index props-index--%d">' % cols]
    for it in items:
        if it.get("tag") not in ("무료", "유료"):
            raise SystemExit("[build_props] 알 수 없는 tag: %r (%s)" % (it.get("tag"), it["id"]))
        sub = ('<span class="props-index-sub">%s</span>' % esc(it["sub"])) if it.get("sub") else ""
        out.append('              <li><span class="props-index-name">%s</span>%s</li>'
                   % (esc(it["name"]), sub))
    out.append("            </ul>")
    return "\n".join(out)


def render_paid(rows, room):
    """유료 장비 — 가격 중심 레저 행. 총액 상한은 «유료 장비» 머리 바로 아래."""
    paid_total = sum(int(r["price"].replace(",", "").replace("원", "")) for r in rows)
    label = ("%d종 모두 " % len(rows)) if len(rows) > 1 else ""
    allmax = ('%s추가 시 최대 +%s원 (대관료 별도)'
              % (label, format(paid_total, ",")))

    out = ['          <ul class="props-paid-list">']
    for r in rows:
        pid = r.get("photo")
        src = photo_for(pid) if pid else None
        ph = ('<img src="%s" alt="%s" loading="lazy" width="600" height="600" data-zoom="1" style="cursor:zoom-in">'
              % (src, esc(r["name"]))) if src else (
              '<span class="props-photo-fallback">%s</span>' % esc(r["name"]))
        sub = ('<span class="props-paid-sub">%s</span>' % esc(r["sub"])) if r.get("sub") else ""
        benefit = ('<span class="props-paid-benefit">%s</span>' % esc(r["benefit"])) if r.get("benefit") else ""
        out.append('            <li class="props-paid-row">'
                   '<span class="props-paid-photo">%s</span>'
                   '<span class="props-paid-info"><span class="props-paid-name">%s</span>%s%s</span>'
                   '<span class="props-paid-price">%s</span></li>'
                   % (ph, esc(r["name"]), sub, benefit, esc(r["price"])))
    out.append("          </ul>")

    head = ('          <div class="props-paid" id="paid-' + esc(room) + '">\n'
            '            <div class="props-paid-head">'
            '<h3 class="props-label">유료 장비</h3>'
            '<span class="props-note">대관 1회당 · 이용 시간과 무관</span></div>\n'
            '            <p class="allmax props-allmax">' + allmax + '</p>\n')
    return head + "\n".join(out) + "\n          </div>"


def render_fabrics(fabrics):
    order = ["오간자", "쉬폰", "공단", "흑백"]
    label = {"오간자": "오간자", "쉬폰": "쉬폰", "공단": "공단", "흑백": "수묵 프린트"}
    buckets = {k: [] for k in order}
    for f in fabrics:
        buckets.setdefault(f["mat"], []).append(f)
    out = []
    for key in order:
        rows = buckets.get(key) or []
        if not rows:
            continue
        out.append('          <div class="props-fabric-group">')
        out.append('            <h3>%s <b>%d</b></h3>' % (label.get(key, key), len(rows)))
        out.append('            <ul class="props-swatches">')
        for f in rows:
            out.append('              <li><span class="props-chip" style="background:%s"></span>'
                       '<span class="props-swatch-name">%s</span><span class="props-swatch-mat">%s</span></li>'
                       % (f["color"], esc(f["name"]), esc(f["mat"])))
        out.append('            </ul>')
        out.append('          </div>')
    return "\n".join(out)


EQ_ORDER = ["지속광", "순간광", "모디파이어", "스탠드·그립", "배경", "기타"]


def render_equipment(items):
    """무료 장비 — 카테고리별 헤어라인 소제목 + 사진 플레이트 그리드. hideLabel 은 캡션 생략."""
    buckets = {}
    for it in items:
        if it.get("tag") == "유료":
            continue
        if it.get("tag") not in ("무료", "유료"):
            raise SystemExit("[build_props] 알 수 없는 tag: %r (%s)" % (it.get("tag"), it["id"]))
        buckets.setdefault(it.get("group", "기타"), []).append(it)
    out = []
    for g in EQ_ORDER:
        rows = buckets.get(g) or []
        if not rows:
            continue
        out.append('          <div class="props-eq-group">')
        out.append('            <h3 class="props-eq-cat">%s <b>%d</b></h3>' % (esc(g), len(rows)))
        out.append('            <ul class="props-eq-grid">')
        for it in rows:
            src = photo_for(it["id"])
            ph = ('<img src="%s" alt="%s" loading="lazy" width="600" height="450">'
                  % (src, esc(it["name"]))) if src else (
                  '<span class="props-photo-fallback">%s</span>' % esc(it["name"]))
            caption = ""
            if not it.get("hideLabel"):
                sub = ('<small>%s</small>' % esc(it["sub"])) if it.get("sub") else ""
                caption = ('<figcaption><span class="props-eq-name">%s</span>%s</figcaption>'
                           % (esc(it["name"]), sub))
            out.append('              <li><figure class="props-eq-figure">'
                       '<span class="props-eq-photo">%s</span>%s</figure></li>'
                       % (ph, caption))
        out.append('            </ul>')
        out.append('          </div>')
    return "\n".join(out)


def render_room_media(room, items):
    if room == "a":
        media = """          <div class="props-plates props-plates--duo">
            <figure class="props-plate">
              <span class="props-plate-frame"><img src="/img/galA-1001-7-wide.jpg" width="1200" height="675" loading="lazy" alt="A룸 동양존 — 붉은 드레이프와 나한상"></span>
              <figcaption>동양존 — 나한상 · 병풍 · 격자 스크린</figcaption>
            </figure>
            <figure class="props-plate">
              <span class="props-plate-frame"><img src="/img/props-horizon.jpg" width="1000" height="750" loading="lazy" alt="A룸 블랙 호리존 — 배경을 비운 기본 상태"></span>
              <figcaption>블랙 호리존 — 배경을 비운 기본 상태</figcaption>
            </figure>
          </div>
"""
        return media + render_props_index(items, 3)
    return """          <div class="props-props-split">
            <figure class="props-plate props-plate--b">
              <span class="props-plate-frame"><img src="/img/galB-1003-1.jpg" width="1000" height="563" loading="lazy" alt="B룸 화이트 티타임 카페 — 레이스 테이블과 통창"></span>
              <figcaption><span>레이스 테이블과 통창</span><span>오후엔 서향 햇빛</span></figcaption>
            </figure>
""" + render_props_index(items, 2) + """
          </div>"""


def panel(doc, room, hidden):
    r = [x for x in doc["rooms"] if x["slug"] == room][0]
    free_n = sum(1 for x in doc["equipment"][room] if x.get("tag", "무료") == "무료") \
        + sum(1 for x in r["items"] if x.get("tag", "무료") == "무료")
    paid_n = len(doc["paid"][room])
    parts = ['    <section id="panel-%s" class="panel props-panel" role="tabpanel" aria-labelledby="tab-%s"%s>'
             % (room, room, " hidden" if hidden else "")]
    parts.append("""      <div class="props-wrap">
        <p class="psum props-psum">__PSUM__</p>
        <section class="props-section" id="equipment-%s">
          <header class="props-shead">
            <h2>조명 · 장비</h2>
            <p class="props-count">장비 %d종 · %s</p>
          </header>
          <p class="props-intro">%s</p>
%s
          <div class="props-freehead">
            <h3 class="props-label">무료 장비</h3>
            <span class="props-note">추가 결제 없이 사용</span>
          </div>
%s
        </section>

        <section class="props-section" id="props-%s">
          <header class="props-shead">
            <h2>%s 소품</h2>
            <p class="props-count">소품 %d종</p>
          </header>
%s
        </section>""" % (
        room, len(doc["equipment"][room]), r["short"],
        ("이 룸에서 쓰는 조명과 장비입니다." if room == "b"
         else "비치 조명은 무료입니다. 조명 기본값을 정해 두지 않으니 원하는 톤으로 직접 세팅하시면 됩니다."),
        render_paid(doc["paid"][room], room),
        render_equipment(doc["equipment"][room]),
        room, r["short"], len(r["items"]),
        render_room_media(room, r["items"])))

    if room == "a":
        parts.append("""
        <section class="props-section" id="fabric">
          <header class="props-shead">
            <h2>원단 (A룸 전용 · 무료)</h2>
            <p class="props-count">14색 · 폭·길이는 현장 확인</p>
          </header>
          <figure class="props-plate props-plate--fabric">
            <span class="props-plate-frame"><img src="/img/props-fabric.jpg" width="1200" height="703" loading="lazy" alt="A룸 원단 색상별 정리 — 오간자 · 쉬폰 · 공단 · 수묵 프린트"></span>
            <figcaption><span>색과 재질만 골라 쓰시면 됩니다</span><span>A룸</span></figcaption>
          </figure>
%s
        </section>""" % render_fabrics(doc["fabrics"]))

    parts.append("""      </div>
    </section>""")
    psum = ("<b>무료 %d</b> · <b>유료 %d</b> — 유료는 대관 1회당 요금입니다." % (free_n, paid_n))
    return "\n".join(parts).replace("__PSUM__", psum)


def main():
    doc = load()
    body = [HEAD]
    body.append(panel(doc, "a", hidden=False))
    body.append(panel(doc, "b", hidden=True))
    body.append(FOOT)
    html = "\n".join(body)

    with io.open(os.path.join(HERE, "props.html"), "w", encoding="utf-8", newline="") as f:
        f.write(html)

    total = sum(len(doc["equipment"][r]) + len(x["items"]) for r in ("a", "b") for x in doc["rooms"] if x["slug"] == r)
    withphoto = 0
    for r in ("a", "b"):
        withphoto += sum(1 for it in doc["equipment"][r] if photo_for(it["id"]))
    for x in doc["rooms"]:
        withphoto += sum(1 for it in x["items"] if photo_for(it["id"]))
    print("[build_props] props.html · items %d (%d with photo) · fabrics %d" % (total, withphoto, len(doc["fabrics"])))


if __name__ == "__main__":
    main()
