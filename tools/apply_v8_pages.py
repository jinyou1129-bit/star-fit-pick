#!/usr/bin/env python3
"""스타핏픽 V8 — LOOK 상세 하단 '이 무드와 비슷한 착장 3선' 블록 교체 + 캐시 버전 일괄 bump (멱등).

  · 기존 정적 '같은 무드의 다른 셀럽 착장' 4편 블록을, 자동 매칭 3선(정적 폴백 + JS 갱신)으로 교체한다.
  · style.css / assets/look-enhance.js 쿼리 버전을 V_LIB 로 맞춘다.
  · 이미 V8 블록이 있으면 건너뛴다.

실행: python3 tools/apply_v8_pages.py [--dry]
"""
import html
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import build_v8_nearby as B  # noqa: E402

V_LIB = "2026112930"
DRY = "--dry" in sys.argv

CAT_TEXT = B.CAT_TEXT


def esc(s):
    return html.escape(str(s or ""), quote=True)


def won(n):
    return f"{int(n):,}원"


def card(r, why):
    alt = f"{r['c']} {r['h']} 착장"
    reasons = (why or ["같은 무드"])[:2]
    return (
        f'<a class="nearby-card" href="look-{r["id"]}.html">'
        '<span class="nearby-media"><picture>'
        + (f'<source srcset="{esc(r["w"])}" type="image/webp">' if r.get("w") else "")
        + f'<img src="{esc(r["i"] or r["w"])}" alt="{esc(alt)}" width="900" height="1200" loading="lazy" decoding="async">'
        "</picture></span>"
        '<span class="nearby-body">'
        '<span class="nearby-why">'
        + "".join(f"<span>{esc(w)}</span>" for w in reasons)
        + "</span>"
        f'<b>{esc(r["c"])} · {esc(r["h"])}</b>'
        f'<small>{esc(r["p"])}{(" · 정품 " + won(r["pr"])) if r.get("pr") else ""}</small>'
        '<span class="nearby-go">착장 보기 →</span>'
        "</span></a>"
    )


def main():
    looks = B.load_looks()
    dates = B.page_dates()
    # build_v8_nearby.main()와 같은 규칙으로 index/picks 계산
    idx = []
    for i, l in enumerate(looks):
        it = l.get("item") or {}
        alt = l.get("alt") or {}
        idx.append({
            "id": l["id"], "c": l.get("celeb", ""), "g": l.get("group", ""),
            "p": l.get("program", ""), "t": l.get("type", ""), "cat": l.get("category", ""),
            "m": l.get("mood") or [], "h": l.get("headline", ""),
            "i": l.get("imageJpg") or l.get("image") or "", "w": l.get("image") or "",
            "pr": B.price(l), "alt": alt.get("price") or 0,
            "n": l.get("num") or (i + 1), "d": dates.get("look-" + l["id"], ""),
        })
    by = {r["id"]: r for r in idx}
    picks = {}
    for a in looks:
        scored = []
        for b in looks:
            if a["id"] == b["id"]:
                continue
            s, why = B.score(a, b)
            scored.append((s, -abs((a.get("num") or 0) - (b.get("num") or 0)), b["id"], why))
        scored.sort(reverse=True)
        out, up, uc = [], {}, {}
        for s, _, bid, why in scored:
            if len(out) >= 3:
                break
            b = next(x for x in looks if x["id"] == bid)
            if up.get(b.get("program"), 0) >= 2 or uc.get(b.get("celeb"), 0) >= 1:
                continue
            up[b.get("program")] = up.get(b.get("program"), 0) + 1
            uc[b.get("celeb")] = uc.get(b.get("celeb"), 0) + 1
            out.append({"id": bid, "why": why[:2]})
        if len(out) < 3:
            for s, _, bid, why in scored:
                if len(out) >= 3:
                    break
                if any(p["id"] == bid for p in out):
                    continue
                out.append({"id": bid, "why": why[:2]})
        picks[a["id"]] = out

    patched = skipped = 0
    for f in sorted(ROOT.glob("look-*.html")):
        s = f.read_text(encoding="utf-8")
        lid = f.stem[len("look-"):]
        if 'id="sfp-nearby"' in s:
            skipped += 1
            continue
        m = re.search(r'      <h2 id="more">.*?(?=      <h2 id="guide">)', s, re.S)
        if not m:
            print("  ! block not found:", f.name)
            continue
        cards = "".join(card(by[p["id"]], p["why"]) for p in picks.get(lid, []))
        new = (
            '      <h2 id="more">이 무드와 비슷한 착장 3선</h2>\n'
            '      <p class="section-sub-sm">무드·카테고리·프로그램이 겹치는 순서로 자동 골랐습니다. 카드를 누르면 그 착장의 정품·대안 가격까지 이어집니다.</p>\n'
            f'      <div class="nearby-grid" id="sfp-nearby" data-look="{esc(lid)}">{cards}</div>\n'
            f'      <a class="look-strip-more" href="posts.html">착장 포스팅 {len(looks)}편에서 더 보기 →</a>\n\n'
        )
        s = s[:m.start()] + new + s[m.end():]
        if not DRY:
            f.write_text(s, encoding="utf-8")
        patched += 1

    # 캐시 버전 bump (전 HTML)
    bumped = 0
    for f in ROOT.glob("*.html"):
        s = f.read_text(encoding="utf-8")
        n = re.sub(r"style\.css\?v=\d+", f"style.css?v={V_LIB}", s)
        n = re.sub(r"look-enhance\.js\?v=\d+", f"look-enhance.js?v={V_LIB}", n)
        if n != s:
            if not DRY:
                f.write_text(n, encoding="utf-8")
            bumped += 1

    print(f"nearby block: patched {patched} · skipped {skipped} · version-bumped {bumped} (dry={DRY})")


if __name__ == "__main__":
    main()
