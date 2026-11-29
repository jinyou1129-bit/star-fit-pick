#!/usr/bin/env python3
"""스타핏픽 V8 — LOOK 상세 우측 '다른 착장 포스팅' 목록을 3선 추천과 일치시키고,
3선 아래에 사진 출처 고지 한 줄을 넣는다 (멱등).

실행: python3 tools/apply_v8_aside.py
"""
import html
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import build_v8_nearby as B  # noqa: E402

NOTE = ('      <p class="nearby-note">카드 사진은 각 착장 포스팅의 대표 컷이며, AI 모델 연출 컷은 모두 가상인물입니다. '
        '나는 SOLO 34기 착장은 방송 화면 캡처입니다.</p>\n')


def esc(s):
    return html.escape(str(s or ""), quote=True)


def short(l):
    h = (l.get("headline") or "").split(" + ")[0]
    h = h.split(" · ")[0]
    return (l.get("celeb") or "") + " · " + h


def main():
    looks = B.load_looks()
    by_id = {l["id"]: l for l in looks}
    idx = {}
    for i, l in enumerate(looks):
        idx[l["id"]] = l.get("num") or (i + 1)
    # picks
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

    n_aside = n_note = 0
    for f in sorted(ROOT.glob("look-*.html")):
        s = f.read_text(encoding="utf-8")
        lid = f.stem[len("look-"):]
        lis = "".join(
            f'<li><a href="look-{esc(p["id"])}.html">{esc(short(by_id[p["id"]]))}</a></li>'
            for p in picks.get(lid, [])
        ) + f'<li><a href="posts.html">{len(looks)}편 전체 보기 →</a></li>'
        new_s, k = re.subn(
            r'(<h3>다른 착장 포스팅</h3>\s*<ul>).*?(</ul>)',
            lambda m: m.group(1) + lis + m.group(2),
            s,
        )
        if k:
            n_aside += 1
            s = new_s
        if 'class="nearby-note"' not in s:
            s = s.replace('      <a class="look-strip-more" href="posts.html">', NOTE + '      <a class="look-strip-more" href="posts.html">', 1)
            n_note += 1
        f.write_text(s, encoding="utf-8")
    print(f"aside updated {n_aside} · note added {n_note}")


if __name__ == "__main__":
    main()
