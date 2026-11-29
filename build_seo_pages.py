#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""검색 유입용 안내 페이지 생성기 — seo_pages.json(값) + seo.template.html(틀) -> <slug>.html

2026-11-29 대표 승인(외부 유입 A): GSC 검색어 중 전용 페이지가 없던 6개를 «질문 하나 = 페이지 하나»로 만든다.
- 값은 rooms.json·props.json·llms.txt 와 같은 사실만 쓴다(과장·추측 금지).
- 계측 3태그 블록은 props.html 에서 그대로 가져온다(사본을 손으로 늘리지 않는다 — 드리프트 방지).
- sitemap 은 build_rooms.build_sitemap 이 이 파일(seo_pages.json)을 읽어 넣는다.

사용:
    python build_seo_pages.py           # 생성물 쓰기
    python build_seo_pages.py --check   # 생성물이 최신인지만 검사
"""
from __future__ import annotations

import html
import io
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SITE = "https://www.nuviestudio.com"
DATA = HERE / "seo_pages.json"
TEMPLATE = HERE / "seo.template.html"
ANALYTICS_SOURCE = HERE / "props.html"

ROOM_LINK = {"a": ("/a", "A룸"), "b": ("/b", "B룸")}


def esc(text: str) -> str:
    return html.escape(str(text or ""), quote=True)


def analytics_block() -> str:
    """props.html 의 계측 <script> 블록을 그대로 가져온다. 못 찾으면 실패(조용한 무계측 금지)."""
    source = ANALYTICS_SOURCE.read_text(encoding="utf-8")
    m = re.search(r"<script>\s*\(function\(\)\{[\s\S]*?</script>", source)
    if not m:
        raise SystemExit("[build_seo_pages] props.html 에서 계측 스크립트 블록을 찾지 못했다")
    return m.group(0)


def render_facts(facts: list) -> str:
    return "\n".join(
        f"            <tr><th>{esc(k)}</th><td>{esc(v)}</td></tr>" for k, v in facts
    )


def render_blocks(blocks: list) -> str:
    out = []
    for block in blocks:
        paras = "\n".join(f"            <p>{esc(p)}</p>" for p in block.get("p") or [])
        out.append(
            '        <section class="gd-sec">\n'
            f"          <h2>{esc(block.get('h2'))}</h2>\n"
            f"{paras}\n"
            "        </section>"
        )
    return "\n".join(out)


def render_faq(faq: list) -> str:
    return "\n".join(
        f'          <details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in faq
    )


def render_related(related: list, titles: dict) -> str:
    return "\n".join(
        f'          <a href="/{esc(slug)}">{esc(titles.get(slug, slug))}</a>' for slug in related
    )


def build_jsonld(page: dict, canonical: str) -> str:
    graph = [
        {
            "@type": "WebPage",
            "@id": canonical + "#page",
            "url": canonical,
            "name": page["title"],
            "description": page["description"],
            "inLanguage": "ko-KR",
            "isPartOf": {"@id": SITE + "/#website"},
        },
        {
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "누비 스튜디오", "item": SITE + "/"},
                {"@type": "ListItem", "position": 2, "name": "공간 안내", "item": SITE + "/props"},
                {"@type": "ListItem", "position": 3, "name": page["h1"], "item": canonical},
            ],
        },
        {
            "@type": "FAQPage",
            "mainEntity": [
                {"@type": "Question", "name": q,
                 "acceptedAnswer": {"@type": "Answer", "text": a}}
                for q, a in page["faq"]
            ],
        },
    ]
    return json.dumps({"@context": "https://schema.org", "@graph": graph},
                      ensure_ascii=False, indent=2)


def generate() -> dict[str, str]:
    doc = json.loads(DATA.read_text(encoding="utf-8"))
    pages = doc["pages"]
    template = TEMPLATE.read_text(encoding="utf-8")
    analytics = analytics_block()
    titles = {p["slug"]: p["h1"] for p in pages}
    out: dict[str, str] = {}
    for page in pages:
        room_key = page.get("room") or "a"
        room_link, room_label = ROOM_LINK.get(room_key, ROOM_LINK["a"])
        canonical = f"{SITE}/{page['slug']}"
        values = {
            "{{TITLE}}": esc(page["title"]),
            "{{DESC}}": esc(page["description"]),
            "{{CANONICAL}}": esc(canonical),
            "{{OG_IMAGE}}": esc(page.get("og_image") or "/img/hero.jpg"),
            "{{ANALYTICS}}": analytics,
            "{{H1}}": esc(page["h1"]),
            "{{ANSWER}}": esc(page["answer"]),
            "{{ROOM}}": esc(room_key),
            "{{BOOKING}}": esc(page.get("booking") or "https://www.hourplace.co.kr/place/61823"),
            # 2026-11-29: 두 룸을 소개하는 페이지는 B룸 예약 버튼을 함께 둔다(대표 지시).
            "{{BOOKING_LABEL}}": esc("A룸 예약" if page.get("booking_b") else "예약하기"),
            "{{BOOKING_B}}": (
                f'          <a class="btn line" href="{esc(page["booking_b"])}">B룸 예약</a>'
                if page.get("booking_b") else ""
            ),
            "{{ROOM_LINK}}": esc(room_link),
            "{{ROOM_LABEL}}": esc(room_label),
            "{{FACTS}}": render_facts(page.get("facts") or []),
            "{{BLOCKS}}": render_blocks(page.get("blocks") or []),
            "{{FAQ}}": render_faq(page.get("faq") or []),
            "{{RELATED}}": render_related(page.get("related") or [], titles),
            "{{JSONLD}}": build_jsonld(page, canonical),
        }
        html_text = template
        for key, value in values.items():
            html_text = html_text.replace(key, value)
        leftover = re.findall(r"\{\{[A-Z_]+\}\}", html_text)
        if leftover:
            raise SystemExit(f"[build_seo_pages] {page['slug']}: 남은 자리표시자 {sorted(set(leftover))}")
        out[f"{page['slug']}.html"] = html_text
    return out


def main(argv: list[str]) -> int:
    check = "--check" in argv
    files = generate()
    stale = []
    for name, content in files.items():
        path = HERE / name
        current = path.read_text(encoding="utf-8") if path.exists() else None
        if current == content:
            continue
        if check:
            stale.append(name)
        else:
            with io.open(path, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(content)
            print(f"  wrote {name} ({len(content):,} chars)")
    if check:
        if stale:
            print("생성물이 최신이 아니다: " + ", ".join(stale))
            print("-> python build_seo_pages.py 를 실행하고 커밋할 것")
            return 1
        print("생성물 최신 OK")
        return 0
    print(f"완료 {len(files)}개 파일")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
