#!/usr/bin/env python3
"""스타핏픽 V8 — LOOK 상세 '비슷한 착장 3선' 데이터 빌드 (멱등).

data/looks.js(78벌)와 각 look-*.html의 datePublished를 읽어
  · data/nearby.js  … window.SFP_LOOK_INDEX(레코드) + window.SFP_NEARBY(3선 매칭 결과)
를 다시 쓴다. 매칭 점수는 assets/look-enhance.js의 nearbyScore와 같은 규칙을 쓴다.

실행: python3 tools/build_v8_nearby.py
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import jsdata  # noqa: E402

LOOKS_JS = (ROOT / "data" / "looks.js").read_text(encoding="utf-8")
OUT = ROOT / "data" / "nearby.js"


def slice_top_literal(text: str, ident: str) -> str:
    start = text.index(ident)
    start = text.index("[", start)
    depth, in_str, esc = 0, None, False
    for i, ch in enumerate(text[start:]):
        if in_str:
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == in_str:
                in_str = None
            continue
        if ch in "\"'":
            in_str = ch
        elif ch == "[":
            depth += 1
        elif ch == "]":
            depth -= 1
            if depth == 0:
                return text[start:start + i + 1]
    raise ValueError("end not found: " + ident)


def load_looks():
    raw = slice_top_literal(LOOKS_JS, "window.SFP_LOOKS")
    return json.loads(jsdata.js_to_json(raw))


def page_dates():
    dates = {}
    for f in ROOT.glob("look-*.html"):
        s = f.read_text(encoding="utf-8")
        m = re.search(r'"datePublished": "(\d{4}-\d{2}-\d{2})', s)
        if m:
            dates["look-" + f.stem[len("look-"):]] = m.group(1)
    return dates


def price(l):
    it = l.get("item") or {}
    return it.get("salePrice") or it.get("price") or 0


def mood_set(l):
    return set(l.get("mood") or [])


CAT_TEXT = {"outer": "아우터", "top": "상의", "bottom": "하의", "dress": "원피스", "shoes": "신발", "acc": "잡화"}
AIRPORT = {"인천국제공항", "김포국제공항"}


def score(a, b):
    s = 0
    reasons = []
    if a.get("celeb") and a.get("celeb") == b.get("celeb"):
        s += 5
        reasons.append("같은 셀럽")
    if a.get("program") and a.get("program") == b.get("program"):
        s += 4
        reasons.append("같은 공항 룩" if b.get("program") in AIRPORT else "같은 프로그램")
    if a.get("group") and a.get("group") == b.get("group"):
        s += 2
    shared = mood_set(a) & mood_set(b)
    if shared:
        s += 3 * len(shared)
        reasons.append("같은 무드")
    if a.get("category") and a.get("category") == b.get("category"):
        s += 2
        reasons.append("같은 " + CAT_TEXT.get(b.get("category"), "카테고리"))
    if a.get("type") and a.get("type") == b.get("type"):
        s += 1
        reasons.append("같은 장면")
    pa, pb = price(a), price(b)
    if pa and pb and abs(pa - pb) <= max(pa, pb) * 0.35:
        s += 1
        reasons.append("비슷한 가격대")
    return s, reasons


def main():
    looks = load_looks()
    dates = page_dates()
    index = []
    for i, l in enumerate(looks):
        it = l.get("item") or {}
        alt = l.get("alt") or {}
        index.append({
            "id": l["id"],
            "c": l.get("celeb", ""),
            "g": l.get("group", ""),
            "p": l.get("program", ""),
            "t": l.get("type", ""),
            "cat": l.get("category", ""),
            "m": l.get("mood") or [],
            "h": l.get("headline", ""),
            "i": l.get("imageJpg") or l.get("image") or "",
            "w": l.get("image") or "",
            "pr": price(l),
            "alt": alt.get("price") or 0,
            "n": l.get("num") or (i + 1),
            "d": dates.get("look-" + l["id"], ""),
        })

    nearby = {}
    for a in looks:
        scored = []
        for b in looks:
            if a["id"] == b["id"]:
                continue
            s, why = score(a, b)
            scored.append((s, -abs((a.get("num") or 0) - (b.get("num") or 0)), b["id"], why))
        scored.sort(reverse=True)
        picks = []
        used_program, used_celeb = {}, {}
        for s, _, bid, why in scored:
            if len(picks) >= 3:
                break
            b = next(x for x in looks if x["id"] == bid)
            if used_program.get(b.get("program"), 0) >= 2 or used_celeb.get(b.get("celeb"), 0) >= 1:
                continue
            used_program[b.get("program")] = used_program.get(b.get("program"), 0) + 1
            used_celeb[b.get("celeb")] = used_celeb.get(b.get("celeb"), 0) + 1
            picks.append({"id": bid, "why": why[:2]})
        if len(picks) < 3:
            for s, _, bid, why in scored:
                if len(picks) >= 3:
                    break
                if any(p["id"] == bid for p in picks):
                    continue
                picks.append({"id": bid, "why": why[:2]})
        nearby[a["id"]] = picks

    payload = (
        "/* 자동 생성 파일 — 직접 고치지 말고 tools/build_v8_nearby.py 를 다시 돌리세요.\n"
        "   LOOK 상세 '이 무드와 비슷한 착장 3선' 매칭 데이터 (window.SFP_LOOK_INDEX / window.SFP_NEARBY). */\n"
        "window.SFP_LOOK_INDEX = " + json.dumps(index, ensure_ascii=False, separators=(",", ":")) + ";\n"
        "window.SFP_NEARBY = " + json.dumps(nearby, ensure_ascii=False, separators=(",", ":")) + ";\n"
    )
    OUT.write_text(payload, encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)} · looks={len(index)} · nearby={len(nearby)} · {len(payload)/1024:.1f}KB")


if __name__ == "__main__":
    main()
