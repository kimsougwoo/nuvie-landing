# -*- coding: utf-8 -*-
"""사이트 글자 서브셋 글꼴 자체 호스팅(2026-09-29) 회귀 잠금.

근거: Pretendard 동적 서브셋(CDN)은 글자 배치 뒤에 조각을 요청해 새로 열 때마다 글꼴이 늦게 바뀌고, 그때 화면의 글이
전부 줄바꿈을 다시 해 밀렸다(/a 360px 뒤로 가기 CLS 0.4~0.6). CDN CSS 는 렌더도 막았다(/a 첫 화면 3.1초).
실제 화면 판정은 nuvie_ux_lab(check_font_ready.py·하네스 S219·S240·S266)이 하고, 여기서는 파일·마크업 계약을 잠근다.
🧊 /b 는 11/11 동결 — b.html 은 옛 글꼴 두 줄 그대로(test_ux0929_1_anchor 의 바이트 동일 검사가 함께 지킨다).
"""
import re
from pathlib import Path

import build_fonts as BF

ROOT = Path(__file__).parent
WEIGHTS = (400, 500, 600, 700)
CDN = "https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/static/pretendard-dynamic-subset.min.css"


def _read(name):
    return (ROOT / name).read_text(encoding="utf-8")


def _head(html):
    return html[: html.index("</head>")]


def test_subset_fonts_exist_and_do_not_carry_reserved_name():
    """OFL Reserved Font Name «Pretendard» — 수정본(서브셋)은 그 이름을 쓰면 안 된다. 라이선스 원문을 함께 싣는다."""
    from fontTools.ttLib import TTFont
    for w in WEIGHTS:
        f = TTFont(str(ROOT / "fonts" / f"nuvie-sans-{w}.woff2"))
        names = {str(r) for r in f["name"].names if r.nameID in (1, 4, 6, 16)}
        assert names and not any("Pretendard" in n for n in names), (w, names)
        assert "NuvieSans" in names
    lic = (ROOT / "fonts" / "LICENSE-Pretendard-OFL.txt").read_text(encoding="utf-8")
    assert "SIL Open Font License" in lic and "Reserved Font Name Pretendard" in lic


def test_subset_covers_every_character_the_site_shows():
    from fontTools.ttLib import TTFont
    need = BF.site_chars(ROOT) - {" "}
    for w in WEIGHTS:
        cmap = TTFont(str(ROOT / "fonts" / f"nuvie-sans-{w}.woff2")).getBestCmap()
        missing = sorted(c for c in need if ord(c) not in cmap and not c.isspace())
        # 원본 Pretendard 에 없는 글자(이모지 등)는 원래도 대체 글꼴이다 — 한글·영숫자는 전부 있어야 한다
        hard = [c for c in missing if ("가" <= c <= "힣") or c.isalnum() and ord(c) < 0x250]
        assert not hard, f"{w}: 서브셋에 빠진 글자 {''.join(hard)[:40]} — build_fonts.py 를 다시 돌릴 것"


def test_site_chars_includes_every_root_html_page():
    """루트 배포 HTML(SEO 파생·price-guide·black-horizon 등)도 글자 집합에 자동 포함된다(2026-12-29 누락 44자 재발 방지)."""
    chars = BF.site_chars(ROOT)
    for name in ("cosplay-studio.html", "dongyang-studio.html", "hanfu-studio.html", "self-photo-studio.html",
                 "studio-rental.html", "white-cafe-studio.html", "price-guide.html", "black-horizon.html",
                 "seo.template.html"):
        page = BF.strip_comments(name, _read(name))
        missing = {c for c in page if c.isprintable() and not c.isspace()} - chars
        assert not missing, f"{name}: {''.join(sorted(missing))[:40]}"


def test_fonts_css_declares_four_weights_with_optional():
    """09-30 대표 결정: font-display: optional — 첫 그리기 전에 없으면 그 페이지는 기기 글꼴로 끝까지(중간 교체·밀림 0).
    swap + preload 는 첫 방문 FCP·LCP 를 +0.4~0.9초 늦췄고, swap 무 preload 는 뒤로 가기 밀림이 커졌다(nuvie_ux_lab 번갈아 실측)."""
    css = _read("fonts.css")
    faces = re.findall(r"@font-face\s*\{([^}]*)\}", css)
    got = {int(re.search(r"font-weight:\s*(\d+)", f).group(1)) for f in faces}
    assert got == set(WEIGHTS)
    for f in faces:
        assert "NuvieSans" in f and "font-display:optional" in f.replace(" ", "")
        assert re.search(r"url\(/fonts/nuvie-sans-\d{3}\.woff2\)", f)


def _assert_new_font_head(html, page):
    head = _head(html)
    pre = [int(w) for w in re.findall(r'<link rel="preload" href="/fonts/nuvie-sans-(\d{3})\.woff2" as="font" type="font/woff2" crossorigin>', head)]
    assert set(pre) <= set(WEIGHTS) and len(pre) == len(set(pre)), (page, pre)
    assert '<link rel="stylesheet" href="/fonts.css">' in head, page
    # optional 방식에서는 CDN Pretendard(swap)가 남아 있으면 NuvieSans 를 못 쓴 페이지가 결국 Pretendard 로 바뀌며 다시 밀린다
    assert CDN not in head and "cdn.jsdelivr.net" not in head, f"{page}: CDN 글꼴이 남아 있다"
    if pre:
        assert head.index("/fonts/nuvie-sans-") < head.index("/styles.css"), f"{page}: preload 는 스타일보다 먼저"


def test_no_font_preload_by_decision():
    """09-30 번갈아 실측: preload(4종·400/700 모두) 는 첫 방문 FCP 를 +0.3~0.8초 늦췄다 → 미리 받지 않는다(새 눈 검수: 잠금 없던 결정)."""
    import build_rooms as BR
    assert BR.FONT_PRELOAD == ()
    for page in ("index.html", "a.html"):
        assert 'rel="preload" href="/fonts/' not in _head(_read(page)), page


def test_home_and_room_a_use_self_hosted_fonts():
    _assert_new_font_head(_read("index.html"), "index.html")
    _assert_new_font_head(_read("a.html"), "a.html")


def test_room_b_keeps_frozen_cdn_font_lines():
    """10/1 /b 1안(대표): /b 도 자체 호스팅 글꼴(함수 이름은 이력 보존)."""
    _assert_new_font_head(_read("b.html"), "b.html")


def test_font_stacks_start_with_nuvie_sans_then_pretendard():
    css = _read("styles.css")
    assert "--label-font:'NuvieSans','Pretendard',sans-serif" in css.replace(" ", "")
    assert re.search(r"body\{font-family:'NuvieSans','Pretendard',system-ui", css.replace(" ", ""))


def test_vercel_caches_fonts_so_back_navigation_needs_no_revalidation():
    """기본값(max-age=0, must-revalidate)이면 뒤로 가기마다 서버 확인 왕복만큼 글꼴이 늦어 첫 화면이 대체 글꼴로 그려진다."""
    import json
    rules = json.loads(_read("vercel.json"))["headers"]
    font = [r for r in rules if r["source"] == "/fonts/(.*)"]
    assert font, "vercel.json 에 /fonts/ 캐시 규칙이 없다"
    value = next(h["value"] for h in font[0]["headers"] if h["key"].lower() == "cache-control")
    assert int(re.search(r"max-age=(\d+)", value).group(1)) >= 86400


def test_vercel_ships_fonts_dir():
    ignore = _read(".vercelignore")
    assert not re.search(r"^fonts/?$", ignore, flags=re.M) and not re.search(r"^\*\.woff2", ignore, flags=re.M)


def test_source_download_rejects_non_woff2_and_skips_existing(tmp_path):
    """원본 주소가 오류 페이지(텍스트)를 돌려주면 글꼴로 저장하지 않고 멈춘다. 이미 있으면 받지 않는다."""
    import pytest
    with pytest.raises(SystemExit):
        BF.ensure_sources(tmp_path / "a", fetch=lambda url: b"Couldn't find the requested file")
    calls = []
    good = lambda url: (calls.append(url), b"wOF2" + b"0" * 10)[1]
    BF.ensure_sources(tmp_path / "b", fetch=good)
    n = len(calls)
    BF.ensure_sources(tmp_path / "b", fetch=good)
    assert n == len(BF.SRC_FILES) and len(calls) == n, "두 번째는 받지 않아야 한다"
