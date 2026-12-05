from __future__ import annotations

from datetime import datetime
from html import escape
from pathlib import Path
from zoneinfo import ZoneInfo
from typing import List, Dict, Any

ROOT_DIR = Path(__file__).resolve().parent
OUTPUT_FILE = ROOT_DIR / "index.html"

SITE_TITLE = "ORBITAL"
SITE_SUBTITLE = "意思決定支援・情報収集ダッシュボード"


def get_groups() -> List[Dict[str, Any]]:
    return [
        {
            "name": "業務 / IT / 戦略",
            "en": "BUSINESS & TECH",
            "accent": "#7aa8ff",
            "items": [
                {
                    "title": "AI News +",
                    "code": "AI",
                    "subtitle": "AI情報収集",
                    "icon": "🤖",
                    "href": "ai_plus/output/index.html",
                },
                {
                    "title": "IT News +",
                    "code": "IT",
                    "subtitle": "IT業界ニュース",
                    "icon": "🖥️",
                    "href": "it_plus/output/index.html",
                },
                {
                    "title": "Idea Trend Engine",
                    "code": "ID",
                    "subtitle": "改善アイデア",
                    "icon": "💡",
                    "href": "IdeaTrendEngine/output/index_im.html",
                },
                {
                    "title": "Strategic IT Suite",
                    "code": "SI",
                    "subtitle": "リスク / 戦略",
                    "icon": "🧭",
                    "href": "Strategic_IT_Suite/output/index.html",
                },
                {
                    "title": "Executive Signal",
                    "code": "EX",
                    "subtitle": "経営シグナル分析",
                    "icon": "📊",
                    "href": "executive_signal/output/index.html",
                },
            ],
        },
        {
            "name": "市場 / 業界",
            "en": "MARKETS & INDUSTRY",
            "accent": "#4fd1c5",
            "items": [
                {
                    "title": "Smart News Viewer",
                    "code": "NW",
                    "subtitle": "総合ニュース",
                    "icon": "📰",
                    "href": "smart_news_viewer/output/index.html",
                },
                {
                    "title": "Market +",
                    "code": "MK",
                    "subtitle": "市場分析",
                    "icon": "📈",
                    "href": "market_plus/output/index.html",
                },
                {
                    "title": "Auto Industry",
                    "code": "AU",
                    "subtitle": "自動車",
                    "icon": "🚗",
                    "href": "auto_industry_suite/output/index.html",
                },
                {
                    "title": "Memory Market +",
                    "code": "MM",
                    "subtitle": "半導体",
                    "icon": "🧠",
                    "href": "memory_market_plus/output/index.html",
                },
                {
                    "title": "PC Industry",
                    "code": "PC",
                    "subtitle": "PC / GPU",
                    "icon": "💻",
                    "href": "pc_industry_suite/output/index.html",
                },
                {
                    "title": "Camera Industry",
                    "code": "CM",
                    "subtitle": "カメラ",
                    "icon": "📷",
                    "href": "camera_industry_suite/output/index.html",
                },
            ],
        },
        {
            "name": "娯楽 / 生活",
            "en": "LIFE & CULTURE",
            "accent": "#ffb547",
            "items": [
                {
                    "title": "Spot Navigator",
                    "code": "SP",
                    "subtitle": "スポット検索",
                    "icon": "📍",
                    "href": "Spot_Selection_Navigator/output/index.html",
                },
                {
                    "title": "Travel Search +",
                    "code": "TR",
                    "subtitle": "旅行",
                    "icon": "✈️",
                    "href": "travel_search_plus/output/index.html",
                },
                {
                    "title": "Dog Info",
                    "code": "DG",
                    "subtitle": "犬情報",
                    "icon": "🐶",
                    "href": "dog_information_suite/output/index.html",
                },
                {
                    "title": "Plot Engine",
                    "code": "PL",
                    "subtitle": "構想 / 文章プロット",
                    "icon": "✍️",
                    "href": "plot_engine/output/index.html",
                },
                {
                    "title": "Photo Finder",
                    "code": "PH",
                    "subtitle": "撮影スポット探索",
                    "icon": "📸",
                    "href": "Photo_Finder/output/index.html",
                },
                {
                    "title": "Watch Hub +",
                    "code": "WH",
                    "subtitle": "映画・配信・アニメ・ゲーム・芸能",
                    "icon": "🎥",
                    "href": "watch_hub_plus/output/index.html",
                },
                {
                    "title": "Entertainment +",
                    "code": "EN",
                    "subtitle": "エンタメ情報",
                    "icon": "🎬",
                    "href": "entertainment_plus/output/index.html",
                },
                {
                    "title": "Gadget +",
                    "code": "GD",
                    "subtitle": "ガジェット",
                    "icon": "📱",
                    "href": "gadget_plus/output/index.html",
                },
                {
                    "title": "Sports +",
                    "code": "SN",
                    "subtitle": "スポーツ",
                    "icon": "⚽",
                    "href": "sports_plus/output/index.html",
                },
                {
                    "title": "Health / Medical +",
                    "code": "HM",
                    "subtitle": "健康・医療情報",
                    "icon": "🩺",
                    "href": "health_medical_plus/output/index.html",
                },
                {
                    "title": "Takarazuka",
                    "code": "TK",
                    "subtitle": "宝塚",
                    "icon": "🎭",
                    "href": "takarazuka_information_suite/output/index.html",
                },
                {
                    "title": "Takarazuka B",
                    "code": "TB",
                    "subtitle": "宝塚_旧版",
                    "icon": "🎟️",
                    "href": "takarazuka_info_B/output/index.html",
                },
            ],
        },
    ]


LOGO_MARK = """<svg class="mark" viewBox="-44 -44 88 88" aria-hidden="true">
      <ellipse class="orbit-b" rx="38" ry="14" transform="rotate(32)"/>
      <ellipse id="orbit-a" class="orbit-a" rx="38" ry="14" transform="rotate(-28)"/>
      <circle class="core" r="11"/>
      <g transform="rotate(-28)"><circle class="sat" r="5.5"><animateMotion dur="9s" repeatCount="indefinite" path="M38,0 A38,14 0 1,1 -38,0 A38,14 0 1,1 38,0"/></circle></g>
    </svg>"""


def exists_file(relative_path: str) -> bool:
    return (ROOT_DIR / relative_path).exists()


def build_card_html(item: Dict[str, str]) -> str:
    is_exists = exists_file(item["href"])
    cls = "card" if is_exists else "card is-missing"
    badge_html = "" if is_exists else '<span class="missing-badge">未生成</span>'
    search = escape(f"{item['title']} {item['subtitle']}".lower())
    return f"""      <a class="{cls}" href="{escape(item['href'])}" data-search="{search}">
        <span class="card-code" aria-hidden="true">{escape(item['code'])}</span>
        <span class="card-body">
          <span class="card-title">{escape(item['title'])}</span>
          <span class="card-sub">{escape(item['subtitle'])}</span>
          {badge_html}
        </span>
        <span class="card-arrow" aria-hidden="true">&rarr;</span>
      </a>"""


def build_section_html(group: Dict[str, Any]) -> str:
    cards_html = "\n".join(build_card_html(item) for item in group["items"])
    return f"""  <section class="section" style="--accent:{group['accent']}">
    <header class="section-head">
      <span class="section-dot" aria-hidden="true"></span>
      <h2>{escape(group['name'])}</h2>
      <span class="section-en">{escape(group['en'])}</span>
      <span class="section-count">{len(group['items'])}</span>
    </header>
    <div class="grid">
{cards_html}
    </div>
  </section>"""


CSS = """
:root {
  --bg: #07090f;
  --panel: #0f1420;
  --panel-hi: #151c2c;
  --line: #1f2838;
  --text: #eef3ff;
  --muted: #8b96ad;
  --dim: #5d6880;
  --blue: #7aa8ff;
  --amber: #ffb547;
}
* { box-sizing: border-box; }
html { -webkit-text-size-adjust: 100%; }
body {
  margin: 0;
  background: var(--bg);
  color: var(--text);
  font-family: "Zen Kaku Gothic New", "Hiragino Sans", "Hiragino Kaku Gothic ProN", "Yu Gothic UI", Meiryo, system-ui, sans-serif;
  font-size: 15px;
  line-height: 1.7;
  min-height: 100vh;
}
.sky {
  position: fixed; inset: 0; z-index: -1; pointer-events: none; overflow: hidden;
  background: radial-gradient(1200px 600px at 85% -10%, rgba(122,168,255,.12), transparent 60%),
              radial-gradient(900px 500px at -10% 110%, rgba(255,181,71,.06), transparent 60%);
}
.sky .ring {
  position: absolute; left: 50%; top: -340px; border: 1px solid rgba(122,168,255,.08); border-radius: 50%;
  transform: translateX(-50%) rotate(-12deg);
}
.wrap { max-width: 1180px; margin: 0 auto; padding: 40px 28px 64px; }

.hero { display: flex; flex-wrap: wrap; align-items: flex-end; justify-content: space-between; gap: 24px; margin-bottom: 36px; }
.brand { display: flex; align-items: center; gap: 18px; }
.mark { width: 76px; height: 76px; flex: none; overflow: visible; }
.mark .orbit-a { fill: none; stroke: var(--blue); stroke-width: 3; }
.mark .orbit-b { fill: none; stroke: var(--blue); stroke-opacity: .25; stroke-width: 1.5; }
.mark .core { fill: var(--text); }
.mark .sat { fill: var(--amber); }
.wordmark { margin: 0; font-family: Oswald, "Segoe UI", sans-serif; font-size: 46px; font-weight: 500; letter-spacing: .3em; line-height: 1; margin-right: -.32em; }
.tagline { margin: 10px 0 0; color: var(--muted); font-size: 14px; letter-spacing: .04em; }

.stats { display: flex; gap: 10px; flex-wrap: wrap; }
.stat { background: rgba(15,20,32,.7); border: 1px solid var(--line); border-radius: 12px; padding: 10px 14px; min-width: 96px; }
.stat b { display: block; font-family: Oswald, "Segoe UI", sans-serif; font-size: 26px; font-weight: 300; line-height: 1.2; font-variant-numeric: tabular-nums; }
.stat span { color: var(--dim); font-family: Oswald, "Segoe UI", sans-serif; font-size: 11px; letter-spacing: .14em; }
.stat.live b::before { content: ""; display: inline-block; width: 7px; height: 7px; border-radius: 50%; background: #4ade80; margin-right: 7px; vertical-align: middle; box-shadow: 0 0 0 3px rgba(74,222,128,.15); }

.search { position: relative; margin-bottom: 34px; }
.search input {
  width: 100%; height: 48px; padding: 0 16px 0 44px; font: inherit; font-size: 15px; color: var(--text);
  background: var(--panel); border: 1px solid var(--line); border-radius: 12px; outline: none; transition: border-color .15s, box-shadow .15s;
}
.search input::placeholder { color: var(--dim); }
.search input:focus { border-color: var(--blue); box-shadow: 0 0 0 4px rgba(122,168,255,.12); }
.search svg { position: absolute; left: 15px; top: 50%; width: 18px; height: 18px; transform: translateY(-50%); stroke: var(--dim); fill: none; stroke-width: 2; }
.search kbd { position: absolute; right: 12px; top: 50%; transform: translateY(-50%); font: 11px/1 inherit; color: var(--dim); border: 1px solid var(--line); border-radius: 6px; padding: 5px 7px; }

.section { margin-bottom: 48px; }
.section-head { display: flex; align-items: baseline; gap: 10px; margin-bottom: 14px; padding-bottom: 10px; border-bottom: 1px solid var(--line); }
.section-dot { width: 9px; height: 9px; border-radius: 50%; background: var(--accent); align-self: center; box-shadow: 0 0 0 4px color-mix(in srgb, var(--accent) 18%, transparent); }
.section h2 { margin: 0; font-size: 19px; font-weight: 500; letter-spacing: .04em; }
.section-en { color: var(--dim); font-family: Oswald, "Segoe UI", sans-serif; font-size: 12px; letter-spacing: .2em; }
.section-count { margin-left: auto; color: var(--muted); font-family: Oswald, "Segoe UI", sans-serif; font-size: 14px; font-weight: 300; font-variant-numeric: tabular-nums; }

.grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(250px, 1fr)); gap: 12px; }
.card {
  --accent-soft: color-mix(in srgb, var(--accent) 14%, transparent);
  display: flex; align-items: center; gap: 14px; padding: 14px 16px; min-height: 76px;
  background: var(--panel); border: 1px solid var(--line); border-radius: 14px;
  color: var(--text); text-decoration: none; position: relative; overflow: hidden;
  transition: transform .18s ease, border-color .18s ease, background .18s ease;
}
.card::before { content: ""; position: absolute; left: 0; top: 14px; bottom: 14px; width: 3px; border-radius: 0 3px 3px 0; background: var(--accent); opacity: 0; transition: opacity .18s; }
.card:hover, .card:focus-visible { transform: translateY(-2px); border-color: color-mix(in srgb, var(--accent) 55%, var(--line)); background: var(--panel-hi); outline: none; }
.card:hover::before, .card:focus-visible::before { opacity: 1; }
.card-code { flex: none; width: 46px; height: 46px; display: grid; place-items: center; font-family: Oswald, "Segoe UI", sans-serif; font-size: 16px; font-weight: 400; letter-spacing: .06em; color: var(--accent); border: 1px solid color-mix(in srgb, var(--accent) 45%, transparent); border-radius: 50%; background: var(--accent-soft); transition: background .18s, color .18s; }
.card:hover .card-code, .card:focus-visible .card-code { background: var(--accent); color: var(--bg); }
.card-body { min-width: 0; flex: 1; display: flex; flex-direction: column; }
.card-title { font-size: 15.5px; font-weight: 500; line-height: 1.45; overflow-wrap: anywhere; }
.card-sub { color: var(--muted); font-size: 13px; line-height: 1.5; margin-top: 2px; }
.card-arrow { color: var(--dim); font-size: 16px; transition: transform .18s, color .18s; }
.card:hover .card-arrow, .card:focus-visible .card-arrow { color: var(--accent); transform: translateX(3px); }
.card.is-missing { opacity: .45; pointer-events: none; }
.missing-badge { display: inline-block; margin-top: 4px; color: #ff8080; font-size: 11px; }
.card.is-hidden, .section.is-hidden { display: none; }

.empty { display: none; text-align: center; color: var(--muted); padding: 40px 0; }
.empty.is-shown { display: block; }

.foot { margin-top: 24px; padding-top: 20px; border-top: 1px solid var(--line); display: flex; justify-content: space-between; flex-wrap: wrap; gap: 8px; color: var(--dim); font-size: 12px; }

@media (max-width: 768px) {
  body { font-size: 16px; }
  .wrap { padding: 28px 16px 48px; }
  .hero { margin-bottom: 26px; }
  .mark { width: 60px; height: 60px; }
  .wordmark { font-size: 36px; }
  .stats { width: 100%; }
  .stat { flex: 1; min-width: 0; padding: 10px 12px; }
  .stat span { font-size: 10px; letter-spacing: .03em; white-space: nowrap; }
  .search kbd { display: none; }
  .grid { grid-template-columns: 1fr; gap: 10px; }
  .card { min-height: 72px; }
  .card-title { font-size: 17px; }
  .card-sub { font-size: 14.5px; }
  .section h2 { font-size: 20px; }
}
@media (prefers-reduced-motion: reduce) {
  .card, .card-arrow, .card-code { transition: none; }
}
"""

SCRIPT = """
(function () {
  var input = document.getElementById('q');
  var empty = document.getElementById('empty');
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduce) { var m = document.querySelector('.mark animateMotion'); if (m && m.parentNode) m.parentNode.removeChild(m); }
  function apply() {
    var q = input.value.trim().toLowerCase();
    var total = 0;
    document.querySelectorAll('.section').forEach(function (sec) {
      var n = 0;
      sec.querySelectorAll('.card').forEach(function (c) {
        var hit = !q || c.getAttribute('data-search').indexOf(q) !== -1;
        c.classList.toggle('is-hidden', !hit);
        if (hit) n++;
      });
      sec.classList.toggle('is-hidden', n === 0);
      total += n;
    });
    empty.classList.toggle('is-shown', total === 0);
  }
  input.addEventListener('input', apply);
  document.addEventListener('keydown', function (e) {
    if (e.key === '/' && document.activeElement !== input) { e.preventDefault(); input.focus(); }
    if (e.key === 'Escape' && document.activeElement === input) { input.value = ''; apply(); input.blur(); }
  });
})();
"""


def build_html(groups: List[Dict[str, Any]], update_time: str) -> str:
    sections_html = "\n\n".join(build_section_html(group) for group in groups)
    tool_count = sum(len(g["items"]) for g in groups)
    rings = "".join(
        f'<span class="ring" style="width:{w}px;height:{w // 2}px"></span>' for w in (900, 1300, 1750)
    )
    return f"""<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{SITE_TITLE}</title>
<meta name="description" content="{SITE_SUBTITLE}">
<meta name="theme-color" content="#07090f">
<meta http-equiv="Cache-Control" content="no-cache, no-store, must-revalidate">
<meta http-equiv="Pragma" content="no-cache">
<meta http-equiv="Expires" content="0">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Oswald:wght@300;400;500&family=Zen+Kaku+Gothic+New:wght@400;500;700&display=swap">
<style>{CSS}</style>
</head>
<body>
<div class="sky" aria-hidden="true">{rings}</div>

<main class="wrap">
  <header class="hero">
    <div class="brand">
    {LOGO_MARK}
      <div>
        <h1 class="wordmark">{SITE_TITLE}</h1>
        <p class="tagline">{SITE_SUBTITLE}</p>
      </div>
    </div>
    <div class="stats">
      <div class="stat"><b>{tool_count}</b><span>TOOLS</span></div>
      <div class="stat"><b>{len(groups)}</b><span>ORBITS</span></div>
      <div class="stat live"><b>{update_time[11:]}</b><span>UPDATED {update_time[:10].replace('-', '.')}</span></div>
    </div>
  </header>

  <div class="search" role="search">
    <svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>
    <input id="q" type="search" placeholder="ツールを検索（例: 半導体、カメラ、AI）" aria-label="ツールを検索" autocomplete="off">
    <kbd>/</kbd>
  </div>

{sections_html}

  <p id="empty" class="empty">該当するツールがありません</p>

  <footer class="foot">
    <span>更新日時：{update_time} JST ・ 1日4回 自動更新</span>
    <span>{SITE_TITLE}</span>
  </footer>
</main>

<script>{SCRIPT}</script>
</body>
</html>
"""


def main() -> None:
    update_time = datetime.now(ZoneInfo("Asia/Tokyo")).strftime("%Y-%m-%d %H:%M")
    groups = get_groups()
    html = build_html(groups, update_time)
    OUTPUT_FILE.write_text(html, encoding="utf-8")
    print(f"Generated: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()