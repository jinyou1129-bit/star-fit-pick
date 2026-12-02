#!/usr/bin/env python3
"""스타핏픽 — 착장 상세 페이지 생성기 (스펙 JSON → look-*.html)

사용: python3 tools/build_look_from_spec.py path/to/spec.json
  spec 은 한 편의 룩 데이터(dict)이며, tools/build_v8_nearby.py·apply_v8_pages.py·
  build_product_jsonld.py 가 이후 단계에서 근접 추천·JSON-LD를 자동 보강한다.
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://starfitpick.netlify.app/"
V_LIB = "2026112930"

NAV = """    <nav class="site-nav" aria-label="주요 메뉴">
      <a href="index.html#looks">착장</a>
      <a href="collections.html">🧭 컬렉션</a>
      <a href="tv.html">📺 드라마·예능<span class="nl"> 허브</span></a>
      <a href="worldcup.html">🏆 <span class="nl">이상형 </span>월드컵</a>
      <a href="personal-color.html">퍼스널컬러</a>
      <a href="posts.html">착장 포스팅</a>
      <a href="guides.html">패션 가이드</a>
      <a href="index.html#mood-test">무드 테스트</a>
      <a href="index.html#how">검증 기준</a>
      <a href="about.html">소개</a>
    </nav>"""

FOOTER = """<footer class="site-footer">
  <div class="wrap foot-grid">
    <div class="foot-about">
      <p class="foot-brand">✦ 스타핏픽</p>
      <p class="foot-desc">화제 착장을 전속 AI 모델 6인이 입은 룩북 · 브랜드·가격 좌표와 가성비 대안.</p>
    </div>
    <div>
      <p class="foot-title">살펴보기</p>
      <ul>
        <li><a href="index.html#looks">착장 좌표 전체</a></li>
        <li><a href="collections.html">상황별 컬렉션</a></li>
        <li><a href="posts.html">착장 포스팅</a></li>
        <li><a href="guides.html">패션 가이드</a></li>
        <li><a href="index.html#mood-test">무드 테스트</a></li>
      </ul>
    </div>
    <div>
      <p class="foot-title">착장 포스팅</p>
      <ul>
        <li><a href="look-goyunjung-chanel-airport.html">고윤정 샤넬 카디건</a></li>
        <li><a href="look-iamsolo34-youngja-track.html">나는 SOLO 영자 트랙 재킷</a></li>
        <li><a href="look-han-sohee-robe-coat.html">한소희 하프 로브 코트</a></li>
      </ul>
    </div>
    <div>
      <p class="foot-title">패밀리 사이트</p>
      <ul>
        <li><a href="https://oneulcheheomdan.netlify.app/" target="_blank" rel="noopener">오늘체험단 ↗<small>무료 체험단·경품·공모전 모음</small></a></li>
        <li><a href="https://yeokdaega.pages.dev/" target="_blank" rel="noopener">오늘역대가 ↗<small>쿠팡·네이버·토스 오늘의 특가</small></a></li>
        <li><a href="https://trippick.pages.dev/" target="_blank" rel="noopener">트립픽 ↗<small>여행 코스·가이드투어 특가 비교</small></a></li>
        <li><a href="https://jinyou1129-bit.github.io/seoul-bites-guide/" target="_blank" rel="noopener">Seoul Bites ↗<small>서울 미식·시장 여행 가이드(영문)</small></a></li>
        <li><a href="https://jinyou1129-bit.github.io/seoul-glow-guide/" target="_blank" rel="noopener">Seoul Glow ↗<small>올리브영·K뷰티 쇼핑 가이드(영문)</small></a></li>
      </ul>
    </div>
    <div>
      <p class="foot-title">안내</p>
      <ul class="foot-legal-nav">
        <li><a href="about.html">사이트 소개</a></li>
        <li><a href="contact.html">문의·정보 수정 요청</a></li>
        <li><a href="privacy.html">개인정보처리방침</a></li>
        <li><a href="terms.html">이용약관</a></li>
      </ul>
    </div>
  </div>
  <div class="wrap foot-bottom">
    <p>© 2026 스타핏픽. 본 사이트는 브랜드·방송사와 제휴 관계가 없는 독립 큐레이션 사이트이며, 제품 정보의 최종 판단과 구매는 이용자에게 있습니다.</p>
    <p class="foot-legal">공정거래위원회가 고시한 「추천·보증 등에 관한 표시·광고 심사지침」에 따라, 이 사이트의 일부 링크는 경제적 대가를 받는 제휴 링크임을 명시합니다.</p>
    <p class="foot-legal coupang-disclosure">이 포스팅은 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다. 네이버 쇼핑커넥트 활동의 일환으로, 판매 발생 시 수수료를 제공받습니다. 네이버 쇼핑커넥트 버튼은 같은 무드의 네이버 판매 상품으로 연결됩니다.</p>
  </div>
</footer>"""

BUY_JS = """
<script>
(function () {
  var items = __ITEMS__;
  var cfg = window.SFP_CONFIG;
  var host = document.getElementById('buy-ootd');
  var LOOK_ID = "__LOOKID__";
  function a(href, label, cls) {
    return '<a class="buy-btn' + (cls ? ' ' + cls : '') + '" href="' + href + '" target="_blank" rel="noopener sponsored">' + label + '</a>';
  }
  function esc(s) { return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;'); }
  var html = '';
  items.forEach(function (o) {
    var nv = cfg.naverPick && cfg.naverPick(o.query);
    html += '<div class="buy-col">' +
      '<p class="buy-kicker">' + esc(o.role) + ' · ' + esc(o.brand) + ' · ' + esc(o.name) + '</p>' +
      '<div class="buy-row">' +
      (nv ? a(nv.u, '네이버 쇼핑커넥트 ↗', 'cta cta-naver') : '') +
      a(cfg.buildLink('coupang', o.query), '쿠팡에서 비슷한 스타일 보기 ↗', 'cta cta-coupang' + (nv ? '' : ' wide')) +
      a(o.officialUrl, '원본 상품·품번 참고 ↗', 'chip') +
      (nv ? '' : a(cfg.buildLink('naver', o.query), '네이버 쇼핑 검색 ↗', 'chip')) +
      a(cfg.buildLink('musinsa', o.query), '무신사 검색 ↗', 'chip') +
      '</div></div>';
  });
  host.innerHTML = html;
  var altBuy = __ALT__;
  var nvAltBuy = cfg.naverPick(altBuy.q || altBuy.query);
  host.insertAdjacentHTML('beforeend',
    '<div class="buy-col"><p class="buy-kicker">대안 · ' + esc(altBuy.name) + ' · ' + altBuy.price.toLocaleString('ko-KR') + '원</p>' +
    '<div class="buy-row">' +
    (nvAltBuy ? a(nvAltBuy.u, '네이버 쇼핑커넥트 ↗', 'cta cta-naver') : '') +
    a(cfg.buildLink('coupang', altBuy.q || altBuy.query), '쿠팡에서 비슷한 스타일 보기 ↗', 'cta cta-coupang' + (nvAltBuy ? '' : ' wide')) +
    a(altBuy.url, '원본 상품·품번 참고 ↗', 'chip') +
    '</div></div>');
  var nvLook = (window.SFP_NAVER_BY_LOOK || {})[LOOK_ID];
  if (nvLook) {
    host.insertAdjacentHTML('beforeend',
      '<div class="buy-col buy-col-feature"><p class="buy-kicker">같은 무드 네이버 판매 상품 · ' + esc(nvLook.p) + '</p>' +
      '<a class="buy-btn cta cta-naver wide" href="' + nvLook.u + '" target="_blank" rel="noopener sponsored">네이버 쇼핑커넥트에서 이 무드 보기 ↗</a></div>');
  }
})();
</script>
"""


def won(n):
    return f"{int(n):,}원"


def esc(s):
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace('"', "&quot;"))


def build(spec):
    look = spec["look"]
    lid = look["id"]
    num = look["num"]
    title = spec["title"]
    desc = spec["description"]
    h1 = spec["h1"]
    og_title = spec.get("ogTitle", title)
    date = spec["date"]  # 2026-12-01
    date_dot = date.replace("-", ".")
    scene = spec["scene"]
    eyebrow_type = spec["eyebrowType"]
    img_base = look["imgBase"]  # e.g. assets/looks/goyunjung-chanel-airport
    ver = look["imgVer"]
    img_alt = look["imageAlt"]
    caption = spec["caption"]  # figcaption inner HTML
    photo_note = spec["photoNote"]
    meta_note = spec.get("metaNote", "")
    sections = spec["sections"]  # [{id,h2,paras,tables?}]
    ootd = look["ootd"]
    total = sum(i["salePrice"] for i in ootd)
    alt = look["alt"]
    item = look["item"]
    sources = look["sources"]
    aside_spec = spec["aside"]
    prev = spec["prev"]
    nxt = spec["next"]
    ld_products_note = spec.get("ldNote", "")

    body_parts = []
    for sec in sections:
        body_parts.append(f'<h2 id="{sec["id"]}">{esc(sec["h2"])}</h2>')
        for p in sec.get("paras", []):
            body_parts.append(f"<p>{p}</p>")
        if sec.get("table"):
            body_parts.append(sec["table"])
    body_html = "\n".join(body_parts)

    # item table (첫 제품 상세 표)
    it = item
    item_table = f"""<table class="article-table">
<tr><th>브랜드</th><td>{esc(it['brand'])}</td></tr>
<tr><th>제품</th><td>{esc(it['name'])}</td></tr>
<tr><th>가격</th><td>{won(it['salePrice'])} (정가 {won(it['price'])} · {esc(it['saleNote'])})</td></tr>
<tr><th>색상</th><td>{esc(it['colors'])}</td></tr>
<tr><th>구매처</th><td><a href="{it['officialUrl']}" target="_blank" rel="noopener sponsored">상품 페이지에서 사이즈·재고 확인 ↗</a></td></tr>
<tr><th>핏</th><td>{esc(it['fit'])}</td></tr>
<tr><th>아쉬운 점</th><td>{esc(it['cons'])}</td></tr>
</table>"""

    ootd_rows = []
    for o in ootd:
        orig = f" <small>(정가 {won(o['price'])})</small>" if o["salePrice"] != o["price"] else ""
        ootd_rows.append(
            f'<tr><th>{esc(o["role"])}</th><td>{esc(o["brand"])} · {esc(o["name"])}<br><b>{won(o["salePrice"])}</b>{orig}<br>'
            f'<span class="muted">{esc(o["note"])}</span></td></tr>')
    ootd_rows.append(f'<tr><th>합계</th><td><b>{won(total)}</b> · {len(ootd)}개 아이템</td></tr>')
    ootd_table = '<table class="article-table">\n' + "\n".join(ootd_rows) + "\n</table>"

    sources_html = "".join(
        f'<li><a href="{u}" target="_blank" rel="noopener nofollow">{esc(t)}</a></li>' for t, u in sources)

    toc = "".join(f'<li><a href="#{s["id"]}">{esc(s["toc"])}</a></li>' for s in sections)

    json_ld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Article",
                "@id": f"{SITE}look-{lid}.html#article",
                "headline": og_title,
                "description": desc,
                "image": [f"{SITE}{img_base}.jpg?v={ver}"],
                "datePublished": f"{date}T00:00:00+09:00",
                "dateModified": f"{date}T00:00:00+09:00",
                "inLanguage": "ko-KR",
                "author": {"@type": "Organization", "name": "스타핏픽", "url": SITE},
                "publisher": {"@type": "Organization", "name": "스타핏픽", "url": SITE},
                "mainEntityOfPage": {"@type": "WebPage", "@id": f"{SITE}look-{lid}.html"},
                "articleSection": "착장 포스팅",
                "keywords": spec["keywords"],
                "about": [],
                "isPartOf": {"@type": "CollectionPage", "@id": f"{SITE}posts.html"},
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "스타핏픽", "item": SITE},
                    {"@type": "ListItem", "position": 2, "name": "착장 포스팅", "item": f"{SITE}posts.html"},
                    {"@type": "ListItem", "position": 3, "name": og_title, "item": f"{SITE}look-{lid}.html"},
                ],
            },
        ],
    }
    json_ld["@graph"][0]["about"] = look.get("ldAbout", [])

    byline = spec.get("byline", "스타핏픽 편집")
    read_min = spec.get("readMin", "6분")

    html = f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="google-adsense-account" content="ca-pub-2984036877244633">
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-2984036877244633" crossorigin="anonymous"></script>
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{SITE}look-{lid}.html">
<link rel="alternate" type="application/rss+xml" title="스타핏픽 RSS" href="{SITE}rss.xml">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta name="theme-color" content="#ffffff">
<meta name="author" content="스타핏픽">
<meta property="og:type" content="article">
<meta property="og:site_name" content="스타핏픽">
<meta property="og:locale" content="ko_KR">
<meta property="og:title" content="{esc(og_title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{SITE}look-{lid}.html">
<meta property="og:image" content="{SITE}{img_base}.jpg?v={ver}">
<meta property="og:image:width" content="900">
<meta property="og:image:height" content="1200">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(og_title)}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{SITE}{img_base}.jpg?v={ver}">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<link rel="preload" as="image" href="{img_base}.webp?v={ver}" type="image/webp">
<link rel="stylesheet" href="style.css?v={V_LIB}">
<script type="application/ld+json">{json.dumps(json_ld, ensure_ascii=False)}</script>
</head>
<body>
<a class="skip" href="#article">본문으로 바로가기</a>
<header class="site-header">
  <div class="wrap nav-row">
    <a class="brand" href="./">
      <span class="brand-mark" aria-hidden="true">✦</span>
      <span class="brand-text">스타핏픽<small>STAR FIT PICK</small></span>
    </a>
{NAV}
    <a class="closet-trigger" href="index.html?closet=1" title="내 옷장 보기">내 옷장 <span class="count" id="closet-count">0</span></a>
    <a class="closet-trigger" href="posts.html">포스팅 {num}편</a>
  </div>
</header>
<main id="article">
  <section class="article-hero">
    <div class="wrap">
      <p class="eyebrow">LOOK {num} · {esc(eyebrow_type)}</p>
      <h1>{esc(h1)}</h1>
      <div class="article-meta">
        <span>{esc(byline)}</span><span>{date_dot}</span><span>읽는 시간 {esc(read_min)}</span>
        <span>{esc(scene)}</span>
      </div>
      <p class="post-note">{photo_note}</p>
    </div>
  </section>
  <div class="wrap article-wrap">
    <article class="article-body">
      <figure class="post-figure">
        <picture>
          <source srcset="{img_base}.webp?v={ver}" type="image/webp">
          <img src="{img_base}.jpg?v={ver}" alt="{esc(img_alt)}" width="900" height="1200" loading="eager" fetchpriority="high" decoding="async">
        </picture>
        <figcaption>{caption}</figcaption>
      </figure>

{body_html}

      <h2 id="buy">바로 구매 좌표</h2>
      <p class="post-note">이 포스팅은 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다. 네이버 쇼핑커넥트 활동의 일환으로, 판매 발생 시 수수료를 제공받습니다. 네이버 쇼핑커넥트 버튼은 같은 무드의 네이버 판매 상품으로 연결됩니다.</p>
      <div class="buy-panel" id="buy-ootd"></div>
      <noscript><p class="post-note">구매 링크는 JavaScript로 생성됩니다. <a href="{item['officialUrl']}" target="_blank" rel="noopener sponsored">대표 상품 페이지</a></p></noscript>
      <p class="line-legend look-buy-legend"><b>표기 기준</b> <span class="line-badge worn">✓ 실착 라인</span> 원본 사진·방송 화면과 대조해 착용을 확인 · <span class="line-badge match">✓ 브랜드 매칭</span> 브랜드·품번·판매가를 판매처에서 확인한 실제 판매 제품(실착 사진 미확보 포함) · <span class="line-badge alt">≈ 무드 대안</span> 같은 무드로 고른 다른 브랜드 제품으로 동일 제품이 아닙니다.</p>

      <h2 id="verify">확인한 것과 확인하지 못한 것</h2>
      <p>{spec['verified']}</p>
      <ul class="source-list">{sources_html}</ul>
      <p class="post-note">가격은 {date_dot} 확인 기준이며 판매처·쿠폰·재고에 따라 달라질 수 있습니다. 이 페이지의 구매 링크는 제휴(어필리에이트) 링크를 포함할 수 있습니다. <a href="privacy.html">자세히</a></p>

      <h2 id="more">이 무드와 비슷한 착장 3선</h2>
      <div class="nearby-grid" id="sfp-nearby" data-look="{lid}"></div>
      <a class="look-strip-more" href="posts.html">착장 포스팅 전체 보기 →</a>

      <h2 id="guide">함께 읽으면 좋은 가이드</h2>
      <a class="post-guide" href="guide-variety-casual.html"><span>GUIDE</span><b>예능 사복으로 배우는 편안한 코디</b><em>읽기 →</em></a><a class="post-guide" href="guide-color-styling.html"><span>GUIDE</span><b>색으로 정리하는 코디, 두 색만 쓰는 법</b><em>읽기 →</em></a><a class="post-guide" href="guide-winter-coat-silhouette.html"><span>GUIDE</span><b>겨울 코트 실루엣 고르는 법</b><em>읽기 →</em></a>
      <nav class="guide-nav" aria-label="착장 포스팅 이전·다음 글"><a class="prev" href="{prev['href']}"><span>← 이전 착장 글</span>{esc(prev['label'])}</a><a class="next" href="{nxt['href']}"><span>다음 착장 글 →</span>{esc(nxt['label'])}</a></nav>
    </article>
    <aside class="article-aside">
      <div class="aside-card">
        <h3>이 글의 목차</h3>
        <ul>{toc}<li><a href="#buy">바로 구매 좌표</a></li><li><a href="#verify">확인한 것과 확인하지 못한 것</a></li></ul>
      </div>
      <div class="aside-card">
        <h3>한눈에 보기</h3>
        <dl class="spec-mini">
          {aside_spec}
        </dl>
      </div>
      <div class="aside-card">
        <h3>다른 착장 포스팅</h3>
        <ul><li><a href="{prev['href']}">{esc(prev['label'])}</a></li><li><a href="{nxt['href']}">{esc(nxt['label'])}</a></li><li><a href="posts.html">전체 보기 →</a></li></ul>
      </div>
    </aside>
  </div>
</main>
{FOOTER}
<script src="data/coupang-links.js?v=2026112915"></script>
<script src="data/naver-links.js?v=2026112915"></script>
<script src="data/config.js?v=2026112221"></script>
<script>window.SFP_LOOK_DATA={{ "look": {json.dumps(look, ensure_ascii=False)} }};</script>
<script src="assets/look-enhance.js?v={V_LIB}"></script>{BUY_JS.replace("__ITEMS__", json.dumps([{k: o[k] for k in ("role", "brand", "name", "officialUrl", "query")} for o in ootd], ensure_ascii=False)).replace("__ALT__", json.dumps(alt, ensure_ascii=False)).replace("__LOOKID__", lid)}
</body>
</html>
"""
    out = ROOT / f"look-{lid}.html"
    out.write_text(html, encoding="utf-8")
    print("wrote", out, len(html))


if __name__ == "__main__":
    spec_path = pathlib.Path(sys.argv[1])
    build(json.loads(spec_path.read_text(encoding="utf-8")))
