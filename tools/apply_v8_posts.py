#!/usr/bin/env python3
"""스타핏픽 V8 — posts.html 정적 카드에 최신순·가격·NEW 정렬 데이터 주입 (멱등).

  · 각 post-card에 data-num(LOOK 번호) · data-price(대표 정품가)를 붙인다.
  · 카드를 LOOK 번호 내림차순(최신)으로 재배열한다.
  · 최신 6편에 <span class="post-new">NEW</span> 배지를 넣는다.
  · 정렬 셀렉트(#post-sort)를 한 번만 추가한다.
  · 장면 카운터 문구(전체 80편 · 공항패션 34 · 예능 29 · 일상 17)를 실제 칩 숫자와 맞춘다.

실행: python3 tools/apply_v8_posts.py
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import build_v8_nearby as B  # noqa: E402

POSTS = ROOT / "posts.html"


def main():
    looks = B.load_looks()
    by_id = {l["id"]: l for l in looks}
    num_of = {}
    for i, l in enumerate(looks):
        num_of[l["id"]] = l.get("num") or (i + 1)

    s = POSTS.read_text(encoding="utf-8")
    blocks = re.findall(r'<a class="post-card".*?</a>', s, re.S)
    assert len(blocks) == 80, len(blocks)

    new_blocks = []
    for b in blocks:
        m = re.search(r'href="look-([^"]+)\.html"', b)
        lid = m.group(1)
        look = by_id[lid]
        num = num_of[lid]
        price = B.price(look)
        # 열린 태그 정리
        open_end = b.index(">") + 1
        open_tag = b[:open_end]
        open_tag = re.sub(r'\sdata-num="\d+"', "", open_tag)
        open_tag = re.sub(r'\sdata-price="\d+"', "", open_tag)
        open_tag = re.sub(r'\sdata-save="\d+"', "", open_tag)
        rate = max(0, round((1 - (look.get("alt") or {}).get("price", price) / price) * 100)) if price else 0
        open_tag = open_tag.replace('<a class="post-card"', '<a class="post-card" data-num="%d" data-price="%d" data-save="%d"' % (num, price, rate))
        body = b[open_end:]
        body = re.sub(r'<span class="post-new">NEW</span>', "", body)
        new_blocks.append((num, lid, open_tag, body))

    latest6 = {lid for _, lid, _, _ in sorted(new_blocks, key=lambda x: -x[0])[:6]}
    new_blocks.sort(key=lambda x: -x[0])

    out = []
    for num, lid, open_tag, body in new_blocks:
        badge = '<span class="post-new">NEW</span>' if lid in latest6 else ""
        out.append(open_tag + badge + body)

    start = s.index('<div class="post-grid" id="post-grid">') + len('<div class="post-grid" id="post-grid">')
    end = s.index('</div>', s.index('<div class="empty"', start)) if '<div class="empty"' in s[start:] else None
    # post-grid는 카드 묶음 뒤 </div>로 닫힌다. 카드 블록 사이 공백까지 포함해 교체한다.
    grid_end = s.index("</div>", s.rindex(new_blocks[-1][3]) if False else start)
    # 안전하게: 첫 카드 시작부터 마지막 카드 끝까지를 교체
    first_start = s.index(blocks[0], start)
    last = blocks[-1]
    last_end = s.index(last, start) + len(last)
    s2 = s[:first_start] + "\n" + "\n".join(out) + "\n" + s[last_end:]

    # 정렬 셀렉트
    if 'id="post-sort"' not in s2:
        summary_mark = '<p class="filter-summary" id="post-summary"'
        sort_ui = (
            '      <div class="post-sort">\n'
            '        <label for="post-sort">정렬</label>\n'
            '        <select id="post-sort">\n'
            '          <option value="latest">최신순</option>\n'
            '          <option value="price-low">낮은 가격순</option>\n'
            '          <option value="discount">할인율 높은 순</option>\n'
            '        </select>\n'
            '      </div>\n      '
        )
        s2 = s2.replace(summary_mark, sort_ui + summary_mark, 1)

    s2 = s2.replace("<b>전체 78편</b> · 공항패션 30 · 예능 29 · 일상 17", "<b>전체 80편</b> · 공항패션 34 · 예능 29 · 일상 17")
    n80 = sum(1 for l in looks if B.price(l) and max(0, round((1 - (l.get("alt") or {}).get("price", B.price(l)) / B.price(l)) * 100)) >= 80)
    s2 = re.sub(r'<small id="post-heat-count">\d+</small>', f'<small id="post-heat-count">{n80}</small>', s2)

    # 정렬 스크립트
    if "post-sort')" not in s2:
        hook = "  renderRecent();\n})();"
        js = """  /* ---------- V8 정렬: 최신순 · 낮은 가격순 · 할인율 높은 순 ---------- */
  var sortSel = document.getElementById('post-sort');
  if (sortSel) {
    sortSel.addEventListener('change', function () {
      var v = sortSel.value;
      var arr = cards.slice();
      if (v === 'price-low') arr.sort(function (a, b) { return Number(a.getAttribute('data-price') || 0) - Number(b.getAttribute('data-price') || 0); });
      else if (v === 'discount') arr.sort(function (a, b) { return Number(b.getAttribute('data-save') || 0) - Number(a.getAttribute('data-save') || 0); });
      else arr.sort(function (a, b) { return Number(b.getAttribute('data-num') || 0) - Number(a.getAttribute('data-num') || 0); });
      var grid = document.getElementById('post-grid');
      arr.forEach(function (c) { grid.appendChild(c); });
      render();
    });
  }

  renderRecent();
})();"""
        s2 = s2.replace(hook, js)

    POSTS.write_text(s2, encoding="utf-8")
    print("posts.html updated ·", len(out), "cards · NEW", len(latest6))


if __name__ == "__main__":
    main()
