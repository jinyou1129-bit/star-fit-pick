#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""스타핏픽 V9 — 상황별 큐레이션 collections.html 생성 (멱등).

data/looks.js 를 읽어 4개 테마 컬렉션(겨울 공항 아우터 · 10만 원 이하 가성비 ·
소개팅·데이트 페미닌 · 미니멀 데일리)을 골라 정적 페이지로 만든다.
실행: python3 tools/build_collections.py
"""
import html
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import build_v8_nearby as B  # noqa: E402

SITE = "https://starfitpick.netlify.app/"
V = "2026112930"
OUT = ROOT / "collections.html"


def esc(s):
    return html.escape(str(s or ""), quote=True)


def won(n):
    return f"{int(n):,}원"


def price(l):
    it = l.get("item") or {}
    return it.get("salePrice") or it.get("price") or 0


def save_rate(l):
    p = price(l)
    a = (l.get("alt") or {}).get("price") or p
    return max(0, round((1 - a / p) * 100)) if p else 0


def by_num(l):
    return l.get("num") or 0


def card(l):
    rate = save_rate(l)
    alt = (l.get("alt") or {})
    tag = (l.get("show") or "") + (" · " + B.CAT_TEXT.get(l.get("category"), "") if l.get("category") else "")
    return f'''<a class="post-card" href="look-{esc(l["id"])}.html" data-type="{esc(l.get("type"))}" data-cat="{esc(l.get("category"))}">
          <span class="post-card-media"><picture><source srcset="{esc(l.get("image"))}" type="image/webp"><img src="{esc(l.get("imageJpg") or l.get("image"))}" alt="{esc(l.get("imageAlt") or (l.get("celeb") + " " + l.get("headline")))}" width="900" height="1200" loading="lazy" decoding="async"></picture><span class="post-card-tag">{esc(tag)}</span></span>
          <span class="post-card-body">
            <span class="who">{esc(l.get("celeb"))} · {esc(l.get("group"))}</span>
            <h3>{esc(l.get("celeb"))} {esc(l.get("headline"))}</h3>
            <p>{esc(l["item"]["brand"])} · {won(price(l))}{(" · 대안 " + won(alt.get("price")) + " (" + str(rate) + "%↓)") if alt.get("price") else ""}</p>
            <span class="pp">{won(price(l))}<small>대안 {won(alt.get("price")) if alt.get("price") else "-"}</small></span>
          </span>
        </a>'''


def main():
    looks = B.load_looks()
    looks_new = sorted(looks, key=by_num, reverse=True)

    def pick(pred, n=6, key=None):
        arr = [l for l in looks if pred(l)]
        arr.sort(key=key or (lambda l: -by_num(l)))
        return arr[:n]

    cols = [
        {
            "id": "airport-outer",
            "emoji": "✈️",
            "title": "겨울 공항 아우터",
            "sub": "입국·출국 사진에서 실제로 확인된 아우터만",
            "desc": "11월 공항 사진은 대부분 아우터로 결정됩니다. 무스탕·퍼·레더·롱코트까지, 공항에서 실제로 입고 걸어 나온 아우터만 모았습니다. 기장과 색이 다른 룩을 나란히 두고 내 키에 맞는 기장을 고르세요.",
            "items": pick(lambda l: l.get("type") == "airport" and l.get("category") == "outer", 6),
        },
        {
            "id": "under-100k",
            "emoji": "💸",
            "title": "10만 원 이하 가성비 룩",
            "sub": "대안템 10만 원 이하로 완성하는 같은 무드",
            "desc": "정품이 100만 원을 넘어도, 같은 무드의 대안으로 바꾸면 10만 원 이하로 떨어지는 룩을 모았습니다. 절약률이 큰 순서로 놓았으니, 예산이 정해져 있다면 여기서 먼저 고르세요.",
            "items": pick(lambda l: (l.get("alt") or {}).get("price", 10 ** 9) <= 100000, 6,
                         key=lambda l: (-save_rate(l), -by_num(l))),
        },
        {
            "id": "date-feminine",
            "emoji": "💗",
            "title": "소개팅·데이트 페미닌 룩",
            "sub": "부드러운 질감과 여린 색으로",
            "desc": "퍼프 블라우스, 랩 원피스, 니트와 스커트처럼 몸의 선을 부드럽게 만드는 조합만 골랐습니다. 상대를 만나러 가는 날, 너무 꾸미지 않았는데 정돈돼 보이는 쪽으로 맞췄습니다.",
            "items": pick(lambda l: ("lovely" in (l.get("mood") or [])) and l.get("category") in ("top", "dress", "outer"), 6),
        },
        {
            "id": "minimal-daily",
            "emoji": "🤍",
            "title": "미니멀 데일리룩",
            "sub": "무채색 두 색, 실루엣으로 말하기",
            "desc": "출근·등교·주말 외출까지 매일 손이 가는 무채색 조합입니다. 색을 두 가지로 줄이고, 대신 소재의 결(가죽·울·니트)을 다르게 섞은 룩을 모았습니다.",
            "items": pick(lambda l: "minimal" in (l.get("mood") or []), 6),
        },
    ]

    crumbs = [
        {"@type": "ListItem", "position": 1, "name": "스타핏픽", "item": SITE},
        {"@type": "ListItem", "position": 2, "name": "상황별 컬렉션", "item": SITE + "collections.html"},
    ]
    item_list = []
    pos = 1
    for c in cols:
        for l in c["items"]:
            item_list.append({"@type": "ListItem", "position": pos,
                              "url": SITE + "look-" + l["id"] + ".html",
                              "name": f'{l.get("celeb")} · {l.get("headline")}'})
            pos += 1
    schema = {"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "@id": SITE + "collections.html#page",
         "url": SITE + "collections.html", "name": "상황별 컬렉션 | 스타핏픽",
         "description": "겨울 공항 아우터, 10만 원 이하 가성비 룩, 소개팅·데이트 페미닌 룩, 미니멀 데일리룩까지 상황별로 고른 화제 착장 컬렉션.",
         "inLanguage": "ko-KR", "isPartOf": {"@type": "WebSite", "@id": SITE + "#website"},
         "breadcrumb": {"@id": SITE + "collections.html#breadcrumb"}},
        {"@type": "BreadcrumbList", "@id": SITE + "collections.html#breadcrumb", "itemListElement": crumbs},
        {"@type": "ItemList", "@id": SITE + "collections.html#items", "name": "상황별 컬렉션 착장",
         "numberOfItems": len(item_list), "itemListElement": item_list},
    ]}

    head_src = (ROOT / "index.html").read_text(encoding="utf-8")
    header = head_src[head_src.index('<header class="site-header">'):head_src.index("</header>") + len("</header>")]
    header = header.replace('<a href="collections.html">🧭 컬렉션</a>', '<a href="collections.html" aria-current="page">🧭 컬렉션</a>')
    foot_src = (ROOT / "index.html").read_text(encoding="utf-8")
    footer = foot_src[foot_src.index('<footer class="site-footer">'):foot_src.index("</footer>") + len("</footer>")]

    chips = "".join(f'<a href="#{c["id"]}">{c["emoji"]} {esc(c["title"])} <small>{len(c["items"])}벌</small></a>' for c in cols)

    secs = ""
    for c in cols:
        ids = ",".join(l["id"] for l in c["items"])
        secs += f'''  <section class="col-sec wrap" id="{c["id"]}" aria-labelledby="col-{c["id"]}">
    <div class="section-head">
      <div>
        <p class="eyebrow">COLLECTION · {esc(c["sub"])}</p>
        <h2 id="col-{c["id"]}">{c["emoji"]} {esc(c["title"])} <span class="muted">{len(c["items"])}벌</span></h2>
        <p class="section-sub">{esc(c["desc"])}</p>
      </div>
    </div>
    <div class="post-grid">
      {''.join(card(l) for l in c["items"])}
    </div>
    <a class="col-more" href="index.html?ids={esc(ids)}&sort=recent">이 컬렉션 {len(c["items"])}벌만 모아 보기 <span aria-hidden="true">→</span></a>
    <p class="col-note">선정 기준은 착장 장면·무드·대안가이며, 광고비나 협찬을 받은 착장은 없습니다. 가격은 2026년 11월 29일 확인 기준입니다.</p>
  </section>
'''

    page = f'''<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="google-adsense-account" content="ca-pub-2984036877244633">
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-2984036877244633" crossorigin="anonymous"></script>
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>상황별 컬렉션 — 겨울 공항 아우터·10만 원 이하·데이트·미니멀 | 스타핏픽</title>
<meta name="description" content="겨울 공항 아우터, 10만 원 이하 가성비 룩, 소개팅·데이트 페미닌 룩, 미니멀 데일리룩까지. 화제 착장 80벌을 상황별로 다시 묶어 정품가·가성비 대안과 함께 정리했습니다.">
<link rel="canonical" href="{SITE}collections.html">
<link rel="alternate" type="application/rss+xml" title="스타핏픽 RSS" href="{SITE}rss.xml">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta name="theme-color" content="#ffffff">
<meta name="author" content="스타핏픽">
<meta property="og:type" content="website">
<meta property="og:site_name" content="스타핏픽">
<meta property="og:locale" content="ko_KR">
<meta property="og:title" content="상황별 컬렉션 | 스타핏픽">
<meta property="og:description" content="겨울 공항 아우터부터 미니멀 데일리룩까지, 상황별로 고른 화제 착장 컬렉션. 정품가와 가성비 대안을 나란히.">
<meta property="og:url" content="{SITE}collections.html">
<meta property="og:image" content="{SITE}assets/og-cover.png">\n<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<link rel="stylesheet" href="style.css?v={V}">
<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>
</head>
<body>
<a class="skip" href="#col-airport-outer">본문으로 바로가기</a>
{header}
<main>
  <section class="col-hero wrap">
    <p class="eyebrow">CURATED COLLECTIONS · 2026.11</p>
    <h1>상황별 컬렉션<br>오늘 입을 옷을 장면으로 고릅니다</h1>
    <p>공항에 가는 날, 소개팅이 있는 날, 그냥 매일 입는 날. 화제 착장 80벌을 장면과 예산으로 다시 묶었습니다. 각 컬렉션은 정품가와 같은 무드의 가성비 대안을 함께 보여 주고, 카드를 누르면 착장 상세에서 사진 출처까지 확인할 수 있습니다.</p>
    <div class="col-chips">{chips}</div>
  </section>
{secs}
  <section class="wrap" style="padding:8px 0 40px">
    <div class="col-cross">
      <a href="tv.html"><b>📺 드라마·예능·공항 허브</b><small>방송별로 착장 모아보기</small></a>
      <a href="personal-color.html"><b>🎨 퍼스널컬러 1분 테스트</b><small>내 톤에 맞는 착장 추천</small></a>
      <a href="worldcup.html"><b>🏆 이상형 월드컵</b><small>16강으로 취향 찾기</small></a>
    </div>
    <p class="col-note">이미지는 스타핏픽 전속 AI 모델 6인이 실제 제품을 착용한 연출 컷이며 모델은 가상 인물입니다. 나는 SOLO 34기 착장은 방송 화면 캡처입니다. 브랜드·정가는 공식 판매처 표기 기준이고, 구매 링크는 제휴 링크를 포함할 수 있습니다.</p>
  </section>
</main>
{footer}
<script src="data/looks.js?v={V}"></script>
</body>
</html>
'''
    OUT.write_text(page, encoding="utf-8")
    print("collections.html", len(page), "bytes ·", sum(len(c["items"]) for c in cols), "cards")


if __name__ == "__main__":
    main()
