# -*- coding: utf-8 -*-
"""배경 세팅 페이지 — 2026-12-16 대표 지시(최상단 탭 독립 페이지).

/background-setup 한 장. 대표 선택 템플릿(setupZones)을 블랙호리존·동양풍존 두 섹션으로 보여준다.
상단 내비게이션(비치 소품 옆 06)에서 바로 들어오며, 비치 소품 탭 안에는 두지 않는다.
템플릿 태그 제안: A-BH-01~06(블랙호리존) / A-DY-01(동양풍존) = 방(A/B)-존(BH/DY)-순번.
데이터 = props.json / 사진 = img/setup/ + 기존 랜딩 이미지
"""
import html as _html
import io
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "props.json")
ANALYTICS_SOURCE = os.path.join(HERE, "props.html")


def analytics_block():
    """props.html 의 계측 <script> 블록을 그대로 가져온다(사본을 손으로 늘리지 않는다)."""
    with io.open(ANALYTICS_SOURCE, encoding="utf-8") as f:
        source = f.read()
    m = re.search(r"<script>\s*\(function\(\)\{[\s\S]*?</script>", source)
    if not m:
        raise SystemExit("[build_setup] props.html 에서 계측 스크립트 블록을 찾지 못했다")
    return m.group(0)


def esc(s):
    return _html.escape(s or "", quote=True)


def item_class(it):
    return "setup-item setup-item--land" if it.get("orientation") == "landscape" else "setup-item setup-item--port"


def render_cards(items, indent="            "):
    cards = []
    for it in items:
        dims = ""
        if it.get("width") and it.get("height"):
            dims = ' width="%d" height="%d"' % (int(it["width"]), int(it["height"]))
        cls = item_class(it)
        pad = indent
        cards.append(
            '%s<figure class="%s" data-template="%s">\n'
            '%s  <div class="setup-frame"><img src="%s" alt="%s" loading="lazy"%s></div>\n'
            '%s  <figcaption><span class="setup-tag">%s</span><span class="setup-desc">%s</span></figcaption>\n'
            '%s</figure>' % (pad, cls, esc(it.get("tag")), pad, esc(it["src"]), esc(it["alt"]), dims,
                             pad, esc(it.get("tag")), esc(it["caption"]), pad)
        )
    return "\n".join(cards)


def render_rows(items):
    """행 래퍼 — 1행 2:1(lead, gap 제외 후 정확히 2:1 → 3:2·3:4 높이 동일), 2행 4열, 가로 2장은 2열."""
    if not items:
        return ""
    if len(items) >= 2 and items[0].get("orientation") == "landscape" and items[1].get("orientation") != "landscape":
        rows = [("setup-row setup-row--lead", items[:2])]
        rest = list(items[2:])
        # 끝에 붙은 가로 2장은 별도 pair 행으로(블랙호리존 신규 템플릿), 앞의 세로들은 기존 grid 유지.
        tail = []
        while len(rest) >= 2 and rest[-1].get("orientation") == "landscape" and rest[-2].get("orientation") == "landscape":
            tail = rest[-2:] + tail
            rest = rest[:-2]
        if rest:
            rows.append(("setup-row setup-row--grid", rest))
        if tail:
            rows.append(("setup-row setup-row--pair", tail))
    elif all(it.get("orientation") == "landscape" for it in items):
        rows = [("setup-row setup-row--pair", items)]
    else:
        rows = [("setup-row setup-row--grid", items)]
    out = []
    for cls, row_items in rows:
        out.append(
            '            <div class="%s">\n%s\n            </div>' % (cls, render_cards(row_items, "              "))
        )
    return "\n".join(out)


def render_jumps(zones):
    links = []
    for z in zones:
        links.append(
            '            <a href="#%s"><span class="setup-jump-name">%s</span>'
            '<span class="setup-jump-count">템플릿 %d종</span></a>'
            % (esc(z.get("id")), esc(z.get("title")), len(z.get("items") or []))
        )
    return "\n".join(links)


GUIDE = (
    '      <section class="setup-guide" id="setup-inquiry" aria-labelledby="setup-guide-title">\n'
    '        <div class="setup-wrap setup-guide-grid">\n'
    '          <div class="setup-guide-copy">\n'
    '            <h2 id="setup-guide-title">이용 방식과 요금</h2>\n'
    '            <p><b>원단·소품 직접 배치 · 무료</b><br>원단·소품·가구를 직접 배치하실 수 있습니다. 세팅과 철거는 이용 시간 안에 직접 진행해 주시고, 사용하신 소품은 원래 자리로 돌려놓아 주세요. 기존처럼 무료로 운영합니다.</p>\n'
    '            <p><b>기본 세팅 · 24,000원</b><br>원단 1색만 걸어드립니다. 소품 배치는 포함되지 않습니다.</p>\n'
    '            <p><b>템플릿 세팅 · 1개 48,000원</b><br>2개 이상은 템플릿당 40,000원(2개 80,000원)입니다. 공개된 템플릿 10종 중에서 선택하실 수 있습니다.</p>\n'
    '            <p><b>신규 커스텀 세팅 · 가격 상담 필요</b><br>템플릿에 없는 새로운 배경을 요청하실 수 있습니다. 최소 1주 전 예약과 상담이 필요하며, 가능 여부와 견적은 상담 후 안내드립니다.</p>\n'
    '            <p class="setup-install">모든 요금은 부가세 포함이며 대관료는 별도입니다.<br>유료 세팅의 세팅 및 철거는 예약하신 시간 안에 진행됩니다.</p>\n'
    '            <p>템플릿 1개 기준 세팅 30분·철거 15분입니다. 세팅하는 동안 반대쪽 공간에서 촬영하실 수 있습니다. 템플릿 2개도 첫 배경으로 촬영하시는 동안 다음 배경을 세팅하므로, 실질 촬영 시간은 줄어들지 않습니다.</p>\n'
    '            <p>2시간 예약은 템플릿 1개, 3시간 이상 예약은 템플릿 2개까지 권장합니다.<br>템플릿 수는 결제하신 이용 시간을 기준으로 합니다.</p>\n'
    '            <p>유료 세팅(기본·템플릿)은 최소 1일 전까지 세팅 가능 여부를 확인해 주세요. 신규 커스텀은 최소 1주 전 상담이 필요합니다. 현장 상주일에는 당일 요청이 가능할 수 있으나, 상주하지 않는 날이 대부분입니다.<br>확정 후 다른 템플릿·옵션으로 변경할 수 없으며, 이에 따른 환불도 불가합니다.</p>\n'
    '            <p>유료 세팅 비용은 이용 당일 세팅 전 현장에서 아워플레이스 추가결제로 결제합니다. 추가결제 완료 확인 후 세팅을 시작합니다.</p>\n'
    '            <p class="setup-help">연출 예시는 참고용이며, 세팅·철거 시간은 현장 상황에 따라 달라질 수 있습니다.<br>이용할 템플릿은 예약 전에 아워플레이스 메시지로 알려 주세요.</p>\n'
    '          </div>\n'
    '          <div class="setup-guide-spec">\n'
    '            <p class="setup-format"><b>예약 기준</b> 2시간 예약: 템플릿 1개 / 3시간 이상 예약: 템플릿 2개까지 권장 / 3개 이상: 예약 전 문의 · 유료 세팅 최소 1일 전 확인 / 신규 커스텀 최소 1주 전 상담</p>\n'
    '            <p class="setup-example">예: 3시간 예약 · 템플릿 2개 선택 시 템플릿 이용료 80,000원 (부가세 포함, 대관료 별도)</p>\n'
    '            <a class="btn setup-cta" href="/#availability">빈 시간 보기 &rarr;</a>\n'
    '          </div>\n'
    '        </div>\n'
    '      </section>'
)


COMPARE = (
    '      <section class="setup-compare" id="setup-compare" aria-labelledby="setup-compare-title">\n'
    '        <div class="setup-wrap">\n'
    '          <h2 id="setup-compare-title">배경 세팅 옵션 한눈에 보기</h2>\n'
    '          <div class="setup-options-table-wrap">\n'
    '            <table class="setup-options-table" aria-label="배경 세팅 옵션 비교">\n'
    '              <thead><tr><th>구분</th><th>이용 요금</th><th>구성</th><th>진행 방식</th></tr></thead>\n'
    '              <tbody>\n'
    '                <tr><td>원단·소품 직접 배치</td><td data-label="이용 요금">무료</td><td data-label="구성">원단·소품·가구를 직접 배치하실 수 있습니다.</td><td data-label="진행 방식">세팅과 철거는 이용 시간 안에 직접 진행해 주시고, 사용하신 소품은 원래 자리로 돌려놓아 주세요.</td></tr>\n'
    '                <tr><td>기본 세팅</td><td data-label="이용 요금">24,000원</td><td data-label="구성">원단 1색만 걸어드립니다. 소품 배치는 포함되지 않습니다.</td><td data-label="진행 방식">최소 1일 전까지 가능 여부를 확인해 주세요.</td></tr>\n'
    '                <tr><td>템플릿 세팅</td><td data-label="이용 요금">1개 48,000원<br>2개 이상은 템플릿당 40,000원<br>(2개 80,000원)</td><td data-label="구성">공개된 템플릿 10종 중에서 선택하실 수 있습니다. 천·소품·가구를 함께 배치해 드립니다.</td><td data-label="진행 방식">1개 기준 세팅 30분·철거 15분입니다. 세팅하는 동안 반대쪽 공간에서 촬영하실 수 있으며, 2개를 선택하셔도 실질 촬영 시간은 줄어들지 않습니다.</td></tr>\n'
    '                <tr><td>신규 커스텀 세팅</td><td data-label="이용 요금">가격 상담 필요</td><td data-label="구성">템플릿에 없는 새로운 배경을 요청하실 수 있습니다.</td><td data-label="진행 방식">최소 1주 전 예약과 상담이 필요하며, 가능 여부와 견적은 상담 후 안내드립니다.</td></tr>\n'
    '              </tbody>\n'
    '            </table>\n'
    '          </div>\n'
    '          <p class="setup-compare-note">모든 요금은 부가세 포함이며 대관료는 별도입니다. 유료 세팅 비용은 이용 당일 세팅 전 현장에서 아워플레이스 추가결제로 결제하며, 추가결제 완료 확인 후 세팅을 시작합니다.</p>\n'
    '        </div>\n'
    '      </section>\n'
)

def render_zones(zones):
    sections = []
    total = 0
    for z in zones:
        items = z.get("items") or []
        total += len(items)
        rows = render_rows(items)
        sections.append(
            '        <section class="setup-zone" id="%s">\n'
            '          <div class="setup-zonehead">\n'
            '            <h2>%s</h2>\n'
            '            <p class="setup-count">템플릿 %d종 · A룸</p>\n'
            '          </div>\n'
            '          <div class="setup-index">\n'
            '%s\n'
            '          </div>\n'
            '        </section>' % (esc(z.get("id")), esc(z.get("title")), len(items), rows)
        )
    return "\n".join(sections), total


def build_jsonld(zones):
    url = "https://www.nuviestudio.com/background-setup"
    cards = []
    pos = 0
    for z in zones:
        for it in z.get("items") or []:
            pos += 1
            tag = it.get("tag") or ""
            cards.append({
                "@type": "ListItem",
                "position": pos,
                "item": {
                    "@type": "CreativeWork",
                    "@id": "%s#template-%s" % (url, tag.lower()),
                    "name": "템플릿 %s" % tag,
                    "description": it.get("caption") or "",
                    "image": "https://www.nuviestudio.com" + (it.get("src") or ""),
                },
            })
    graph = [
        {
            "@type": "Service",
            "@id": url + "#service",
            "name": "A룸 배경 세팅 템플릿 · 누비 스튜디오",
            "serviceType": "코스프레 스튜디오 배경 세팅",
            "description": "A룸의 블랙호리존·동양풍존 배경 세팅. 기본 세팅 24,000원, 템플릿 세팅 1개 48,000원·2개 이상 템플릿당 40,000원(2개 80,000원), 신규 커스텀 세팅은 상담 후 견적. 모든 요금 부가세 포함, 대관료는 별도입니다.",
            "url": url,
            "image": ["https://www.nuviestudio.com/img/setup/cherry.jpg",
                      "https://www.nuviestudio.com/img/galA-1001-7-wide.jpg",
                      "https://www.nuviestudio.com/img/setup/dongyang-01.jpg"],
            "provider": {
                "@type": "Organization",
                "@id": "https://www.nuviestudio.com/#business",
                "name": "누비 스튜디오 NUVIE STUDIO",
                "url": "https://www.nuviestudio.com/",
            },
            "areaServed": "서울",
        },
        {
            "@type": "BreadcrumbList",
            "@id": url + "#breadcrumb",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "누비 스튜디오",
                 "item": "https://www.nuviestudio.com/"},
                {"@type": "ListItem", "position": 2, "name": "배경 세팅", "item": url},
            ],
        },
        {
            "@type": "ItemList",
            "@id": url + "#templates",
            "name": "A룸 배경 세팅 템플릿",
            "numberOfItems": pos,
            "itemListElement": cards,
        },
    ]
    return ('<script type="application/ld+json">\n'
            + json.dumps({"@context": "https://schema.org", "@graph": graph},
                         ensure_ascii=False, indent=2)
            + '\n</script>')


HEAD = """<!DOCTYPE html>
<html lang="ko">
<head>
<script src="/analytics-guard.js"></script>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#0B0B0C">
<title>배경 세팅 · A룸 연출 템플릿 — 누비 스튜디오</title>
<meta name="description" content="A룸의 블랙호리존·동양풍존 배경 세팅. 기본 세팅 24,000원, 템플릿 세팅 1개 48,000원·2개 이상 템플릿당 40,000원(2개 80,000원), 신규 커스텀 세팅은 상담 후 견적. 모든 요금 부가세 포함, 대관료는 별도입니다.">
<link rel="canonical" href="https://www.nuviestudio.com/background-setup">
<meta name="robots" content="index,follow">
<meta property="og:type" content="website">
<meta property="og:site_name" content="누비 스튜디오 NUVIE STUDIO">
<meta property="og:title" content="배경 세팅 — 누비 스튜디오">
<meta property="og:description" content="A룸의 블랙호리존·동양풍존 배경 세팅. 기본 세팅 24,000원, 템플릿 세팅 1개 48,000원·2개 이상 템플릿당 40,000원(2개 80,000원), 신규 커스텀 세팅은 상담 후 견적. 모든 요금 부가세 포함, 대관료는 별도입니다.">
<meta property="og:url" content="https://www.nuviestudio.com/background-setup">
<meta property="og:image" content="https://www.nuviestudio.com/img/setup/cherry.jpg">
<meta property="og:locale" content="ko_KR">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:site" content="@nuvie_studio">
<meta name="twitter:title" content="배경 세팅 — 누비 스튜디오">
<meta name="twitter:description" content="A룸의 블랙호리존·동양풍존 배경 세팅. 기본 세팅 24,000원, 템플릿 세팅 1개 48,000원·2개 이상 템플릿당 40,000원(2개 80,000원), 신규 커스텀 세팅은 상담 후 견적. 모든 요금 부가세 포함, 대관료는 별도입니다.">
<meta name="twitter:image" content="https://www.nuviestudio.com/img/setup/cherry.jpg">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="stylesheet" href="/fonts.css">
<link rel="stylesheet" href="/styles.css">
<link rel="stylesheet" href="/props.css">
{{JSONLD}}
{{ANALYTICS}}
</head>
<body data-theme="dark" data-room="setup">
<div id="root">

  <aside class="side">
    <div class="sidetop" style="display:flex;align-items:flex-start;justify-content:space-between;gap:12px">
      <a href="/" style="text-decoration:none;display:block">
        <div style="font-family:var(--label-font);font-weight:700;font-size:25px;letter-spacing:.16em;color:var(--ink);line-height:1">NUVIE</div>
        <div class="brandsub" style="font-size:12px;letter-spacing:.02em;color:var(--accent);margin-top:6px;white-space:nowrap">누비 스튜디오</div>
      </a>
      <button id="themeBtn" aria-label="테마 전환" style="width:34px;height:34px;flex:none;border:1px solid var(--line);background:transparent;color:var(--dim);border-radius:3px;cursor:pointer;font-size:15px;display:inline-flex;align-items:center;justify-content:center">☾</button>
    </div>
    <div class="sidetag" style="color:var(--dim);font-size:12.5px;margin-top:14px;line-height:1.7">배경 세팅 · 연출 예시<br>서울 강서구 · 까치산</div>
    <div class="siderule" style="height:1px;background:var(--line);margin:24px 0"></div>
    <nav class="sidenav" style="display:flex;flex-direction:column;gap:1px">
      <a href="/#rooms" class="nav"><span class="no">01</span> 룸 · 요금</a>
      <a href="/#availability" class="nav"><span class="no">02</span> 빈 시간</a>
      <a href="/a" class="nav"><span class="no">03</span> A룸 상세</a>
      <a href="/b" class="nav"><span class="no">04</span> B룸 상세</a>
      <a href="/props" class="nav"><span class="no">05</span> 비치 소품</a>
      <a href="/background-setup" class="nav active"><span class="no">06</span> 배경 세팅</a>
    </nav>
    <div class="book" style="margin-top:24px;display:flex;flex-direction:column;gap:8px">
      <a class="btn" href="/#availability" style="width:100%">빈 시간 보기</a>
      <a class="book2 btn line" href="/#rooms" style="width:100%">룸 · 요금</a>
    </div>
  </aside>

  <main class="setup-main">
    <header class="setup-hero">
      <div class="setup-wrap setup-hero-grid">
        <div class="setup-hero-copy">
          <p class="setup-crumb"><a href="/">누비 스튜디오</a><span aria-hidden="true">/</span>배경 세팅</p>
          <h1>배경 세팅</h1>
          <p class="setup-lead">소품과 천, 가구를 옮겨 장면에 맞게 꾸민 A룸 배경 세팅입니다. 블랙호리존과 동양풍존에서 연출을 골라 보세요. 원단·소품 직접 배치(무료)와 유료 세팅 3가지(기본·템플릿·신규 커스텀)를 안내합니다.</p>
          <p class="setup-notice">기본 세팅 24,000원 · 템플릿 세팅 1개 48,000원 · 2개 이상 템플릿당 40,000원(2개 80,000원)<br>신규 커스텀 세팅은 상담 후 견적 · 모든 요금 부가세 포함, 대관료는 별도입니다.<br>원단·소품 직접 배치는 무료로 그대로 운영합니다.</p>
          <nav class="setup-jump" aria-label="존 바로가기">
{{JUMPS}}
          </nav>
        </div>
        <figure class="setup-hero-photo">
          <img src="/img/setup/cherry.jpg" width="1500" height="1001" alt="분홍 꽃 가지와 푸른빛 천, 바위 소품을 배치한 A룸 배경 세팅" fetchpriority="high">
        </figure>
      </div>
    </header>

    <div class="setup-wrap">
      <p class="setup-note">A룸의 블랙호리존·동양풍존에서 소품과 천, 가구를 바꿔 연출한 배경 세팅입니다.<br>한 번 만든 배경은 템플릿으로 등록되어 언제든 요청할 수 있습니다. 시즌 한정 템플릿은 추후 안내합니다.</p>
    </div>

    <div class="setup-wrap setup-zones" id="setup-examples">
__ZONES__
    </div>

__GUIDE__

    <footer class="sec" style="padding-top:32px;padding-bottom:48px;border-top:1px solid var(--line)">
      <div class="setup-wrap" style="display:flex;justify-content:space-between;gap:24px;flex-wrap:wrap;color:var(--faint);font-size:12.5px;line-height:1.9">
        <div>서울 강서구 까치산역 도보 10분<br>예약: 아워플레이스<br>문의: 전화 070-8211-1103(10:00~19:00) · 아워플레이스 메시지</div>
        <div class="setup-footer-links">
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
})();
</script>
<script src="/na-conversion.js" defer></script>
<script src="/deadclick.js" defer></script>
<script src="/lightbox.js" defer></script>
</body>
</html>
"""


def main():
    with io.open(DATA, encoding="utf-8") as f:
        doc = json.load(f)
    zones = doc.get("setupZones") or []
    sections, total = render_zones(zones)
    html = HEAD.replace("{{ANALYTICS}}", analytics_block())
    html = html.replace("{{JSONLD}}", build_jsonld(zones))
    html = html.replace("__COUNT__", str(total)).replace("__ZONES__", sections)
    html = html.replace("__GUIDE__", COMPARE + GUIDE).replace("{{JUMPS}}", render_jumps(zones))
    with io.open(os.path.join(HERE, "background-setup.html"), "w", encoding="utf-8", newline="") as f:
        f.write(html)
    print("[build_setup] background-setup.html · zones %d · examples %d" % (len(zones), total))


if __name__ == "__main__":
    main()
