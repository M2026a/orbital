"""Inject the shared ORBITAL header into every tool page.

Runs after the tools have generated their HTML (see .github/workflows/run.yml).
It only adds a header bar and a stylesheet link; the tools' own content and
extraction logic are left untouched. Safe to run repeatedly.
"""
from __future__ import annotations

import hashlib
import re
from datetime import datetime, timedelta
from html import escape
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from generate_index import ROOT_DIR, SITE_TITLE, get_groups

HEAD_START, HEAD_END = "<!-- ORBITAL-SHELL-HEAD:START -->", "<!-- ORBITAL-SHELL-HEAD:END -->"
BODY_START, BODY_END = "<!-- ORBITAL-SHELL:START -->", "<!-- ORBITAL-SHELL:END -->"
BRIEF_START, BRIEF_END = "<!-- ORBITAL-BRIEF:START -->", "<!-- ORBITAL-BRIEF:END -->"
BLOCK_RE = re.compile(
    rf"\s*(?:{re.escape(HEAD_START)}.*?{re.escape(HEAD_END)}|{re.escape(BODY_START)}.*?{re.escape(BODY_END)}"
    rf"|{re.escape(BRIEF_START)}.*?{re.escape(BRIEF_END)})",
    re.S,
)
HEAD_CLOSE_RE = re.compile(r"</head\s*>", re.I)
BODY_OPEN_RE = re.compile(r"<body\b[^>]*>", re.I)

# Tools built from the shared news template: they get the ORBITAL news theme.
NEWS_TOOLS = {
    "ai_plus", "it_plus", "smart_news_viewer", "dog_information_suite", "entertainment_plus",
    "gadget_plus", "auto_industry_suite", "memory_market_plus", "camera_industry_suite", "pc_industry_suite",
    # same template with extra genre pages
    "market_plus", "sports_plus", "health_medical_plus", "takarazuka_information_suite", "takarazuka_info_B",
    "watch_hub_plus",
}

# Leading pictographs on buttons, tabs, badges and headings. Text symbols such as
# ★ (U+2605), ☆ (U+2606) and ₿ are kept because they carry meaning.
EMOJI = (
    "[\U0001F000-\U0001FAFF\u2300-\u23FF\u2600-\u2604\u2607-\u27BF"
    "\u2B00-\u2BFF\uFE0F\u200D\u20E3]"
)
UI_CLASSES = (
    "flt-btn|page-lang-btn|reading-tab|tag|tag-theme|lang-badge|card-lang-btn|open-btn|theme-badge|"
    "filter-label|count-badge|fx-tab|cb-name|rank-open|read-btn|label"
)
# Emoji run to remove; the lookahead keeps it when nothing but the emoji is in the
# element (an icon-only button would otherwise become empty).
LEAD = r"\s*(?:" + EMOJI + r"+\s*)+(?=[^\s<])"
UI_EMOJI_RE = re.compile(
    r"(<(?:button|a|span|div|label)\b[^>]*\bclass=(['\"])(?:[^'\"]*\s)?(?:" + UI_CLASSES + r")(?:\s[^'\"]*)?\2[^>]*>)"
    + LEAD
)
HEADING_EMOJI_RE = re.compile(r"(<h[1-3]\b[^>]*>)" + LEAD)
CELL_EMOJI_RE = re.compile(r"(<t[dh]\b[^>]*>(?:\s*<(?:span|a|b|strong)\b[^>]*>)?)" + LEAD)
NAV_RE = re.compile(r"(<nav\b[^>]*\bclass=(['\"])nav\2[^>]*>)(.*?)(</nav>)", re.S)
NAV_LINK_EMOJI_RE = re.compile(r"(<a\b[^>]*>)" + LEAD)
BUTTON_EMOJI_RE = re.compile(r"(<button\b[^>]*>)" + LEAD)
TITLE_CLASSES = "title|section-title|card-title|app-name|tab-row-label"
TITLE_EMOJI_RE = re.compile(
    r"(<(?:div|span|p)\b[^>]*\bclass=(['\"])(?:[^'\"]*\s)?(?:" + TITLE_CLASSES + r")(?:\s[^'\"]*)?\2[^>]*>)" + LEAD
)
HTML_TAG_RE = re.compile(r"<html\b([^>]*)>", re.I)
TOOL_ATTR_RE = re.compile(r'\s+data-orb-tool="[^"]*"')


def strip_ui_emoji(html: str) -> str:
    """News template: badges, filter chips, tabs, headings and table cells."""
    html = UI_EMOJI_RE.sub(lambda m: m.group(1), html)
    html = HEADING_EMOJI_RE.sub(lambda m: m.group(1), html)
    html = CELL_EMOJI_RE.sub(lambda m: m.group(1), html)
    html = NAV_RE.sub(
        lambda m: m.group(1) + NAV_LINK_EMOJI_RE.sub(lambda n: n.group(1), m.group(3)) + m.group(4), html
    )
    return html


def strip_generic_emoji(html: str) -> str:
    """Other templates: only elements every tool uses the same way."""
    html = BUTTON_EMOJI_RE.sub(lambda m: m.group(1), html)
    html = TITLE_EMOJI_RE.sub(lambda m: m.group(1), html)
    html = HEADING_EMOJI_RE.sub(lambda m: m.group(1), html)
    html = CELL_EMOJI_RE.sub(lambda m: m.group(1), html)
    return html


def tag_tool(html: str, name: str) -> str:
    """Mark <html> with the tool name so per-tool CSS can target it."""
    def repl(m: "re.Match[str]") -> str:
        attrs = TOOL_ATTR_RE.sub("", m.group(1))
        return f'<html{attrs} data-orb-tool="{name}">'
    return HTML_TAG_RE.sub(repl, html, count=1)


# ---------- "今日の要点" brief at the top of news index pages ----------
CARD_SPLIT_RE = re.compile(r"<article class='card item-card'")
MAIN_OPEN_RE = re.compile(r"<div class='main'>")
CARD_ATTR_RE = re.compile(r"data-(themes|lang|score|source|isnew)='([^']*)'")
CARD_TIME_RE = re.compile(r"<span>(\d{4}-\d{2}-\d{2} \d{2}:\d{2})</span>")
CARD_JA_RE = re.compile(r"lang-ja[^']*'><h3>(.*?)</h3>(?:<div class='summary'>(.*?)</div>)?", re.S)
CARD_EN_RE = re.compile(r"lang-en'><h3>(.*?)</h3>(?:<div class='summary'>(.*?)</div>)?", re.S)
CARD_LINK_RE = re.compile(r"<a class='open-btn' href='([^']*)'")
TAG_RE = re.compile(r"<[^>]+>")


def parse_cards(html: str) -> List[Dict[str, Any]]:
    cards = []
    for chunk in CARD_SPLIT_RE.split(html)[1:]:
        chunk = chunk.split("</article>", 1)[0]
        attrs = dict(CARD_ATTR_RE.findall(chunk))
        text = CARD_JA_RE.search(chunk) or CARD_EN_RE.search(chunk)
        link = CARD_LINK_RE.search(chunk)
        when = CARD_TIME_RE.search(chunk)
        if not text or not link:
            continue
        try:
            score = float(attrs.get("score") or 0)
        except ValueError:
            score = 0.0
        cards.append({
            "title": TAG_RE.sub("", text.group(1)).strip(),   # still HTML-escaped, as in the page
            "summary": TAG_RE.sub("", text.group(2) or "").strip(),
            "link": link.group(1),
            "source": attrs.get("source", ""),
            "themes": [t for t in attrs.get("themes", "").split("|") if t and t != "その他"],
            "overseas": attrs.get("lang", "ja") != "ja",
            "new": attrs.get("isnew") == "true",
            "score": score,
            "when": when.group(1) if when else "",
        })
    return cards


PANEL_SPLIT_RE = re.compile(r"<section class='category-panel'>")
PANEL_HEAD_RE = re.compile(r"<h2>(.*?)</h2>")
MINI_SPLIT_RE = re.compile(r"<div class='mini-item'")
MINI_LINK_RE = re.compile(r"<a href='([^']*)'[^>]*>(.*?)</a>", re.S)
MINI_JA_RE = re.compile(r"<span class='lang-ja[^']*'>(.*?)</span>", re.S)
MINI_EN_RE = re.compile(r"<span class='lang-en[^']*'>(.*?)</span>", re.S)
MINI_META_RE = re.compile(r"<div class='mini-meta'>(.*?)</div>", re.S)
MINI_REGION_RE = re.compile(r"data-region='([^']*)'")
MINI_SCORE_RE = re.compile(r"★\s*(\d+)")
MINI_DATE_RE = re.compile(r"(\d{4}-\d{2}-\d{2} \d{2}:\d{2})")


def parse_mini_items(html: str) -> List[Dict[str, Any]]:
    """Category-panel pages (sports, health, watch): short lists per category."""
    items, seen = [], set()
    for panel in PANEL_SPLIT_RE.split(html)[1:]:
        panel = panel.split("</section>", 1)[0]
        head = PANEL_HEAD_RE.search(panel)
        category = TAG_RE.sub("", head.group(1)).strip() if head else ""
        for chunk in MINI_SPLIT_RE.split(panel)[1:]:
            link = MINI_LINK_RE.search(chunk)
            if not link or link.group(1) in ("#", "") or link.group(1) in seen:
                continue
            inner = link.group(2)
            ja, en = MINI_JA_RE.search(inner), MINI_EN_RE.search(inner)
            title = (ja and TAG_RE.sub("", ja.group(1)).strip()) or (en and TAG_RE.sub("", en.group(1)).strip()) \
                or TAG_RE.sub("", inner).strip()
            meta = MINI_META_RE.search(chunk)
            meta_text = meta.group(1) if meta else ""
            score = MINI_SCORE_RE.search(meta_text)
            when = MINI_DATE_RE.search(meta_text)
            region = MINI_REGION_RE.search(chunk)
            seen.add(link.group(1))
            items.append({
                "title": title, "summary": "", "link": link.group(1), "source": category,
                "themes": [category] if category else [],
                "overseas": bool(region) and region.group(1) not in ("JP", "ja"),
                "new": False, "score": float(score.group(1)) if score else 0.0,
                "when": when.group(1) if when else "",
            })
    # no "new" flag on these pages: treat the last 24 hours before the newest item as new
    stamps = sorted(i["when"] for i in items if i["when"])
    if stamps:
        latest = datetime.strptime(stamps[-1], "%Y-%m-%d %H:%M")
        for i in items:
            if i["when"]:
                i["new"] = latest - datetime.strptime(i["when"], "%Y-%m-%d %H:%M") <= timedelta(hours=24)
    return items


def pick_top(cards: List[Dict[str, Any]], n: int = 3) -> List[Dict[str, Any]]:
    pool = [c for c in cards if c["new"]] or cards
    pool = sorted(pool, key=lambda c: (c["score"], c["when"]), reverse=True)
    picked, sources = [], set()
    for c in pool:  # one per source first, so the brief isn't three posts from one feed
        if c["source"] not in sources:
            picked.append(c); sources.add(c["source"])
        if len(picked) == n:
            return picked
    for c in pool:
        if c not in picked:
            picked.append(c)
        if len(picked) == n:
            break
    return picked


def build_brief(cards: List[Dict[str, Any]]) -> str:
    new = [c for c in cards if c["new"]]
    theme_count: Dict[str, int] = {}
    for c in new or cards:
        for t in c["themes"]:
            theme_count[t] = theme_count.get(t, 0) + 1
    top_themes = sorted(theme_count, key=lambda t: -theme_count[t])[:3]
    overseas = sum(1 for c in new if c["overseas"])
    facts = [f'<span><b>{len(new)}</b>件の新着</span>']
    if new:
        facts.append(f'<span>うち海外 <b>{overseas}</b>件</span>')
    if top_themes:
        facts.append(f'<span>多いテーマ：{"、".join(escape(t) for t in top_themes)}</span>')
    items = []
    for i, c in enumerate(pick_top(cards), 1):
        summary = c["summary"]
        source = "" if c["themes"] and c["source"] == c["themes"][0] else escape(c["source"])
        meta = " · ".join(x for x in (source, c["when"][5:].replace("-", "/")) if x)
        theme = f'<span class="orb-brief-theme">{escape(c["themes"][0])}</span>' if c["themes"] else ""
        items.append(
            f'<li><a href="{c["link"]}" target="_blank" rel="noopener noreferrer">'
            f'<span class="orb-brief-no">{i:02d}</span>'
            f'<span class="orb-brief-body"><span class="orb-brief-title">{c["title"]}</span>'
            + (f'<span class="orb-brief-sum">{summary}</span>' if summary else "")
            + f'<span class="orb-brief-meta">{theme}{meta}</span></span></a></li>'
        )
    return (
        f'{BRIEF_START}\n<section class="orb-brief" aria-label="今日の要点">'
        f'<div class="orb-brief-head"><h2>今日の要点</h2><p class="orb-brief-facts">{"".join(facts)}</p></div>'
        f'<ol class="orb-brief-list">{"".join(items)}</ol></section>\n{BRIEF_END}'
    )


def add_brief(html: str) -> str:
    cards = parse_cards(html) or parse_mini_items(html)
    if len(cards) < 5 or not MAIN_OPEN_RE.search(html):
        return html
    brief = build_brief(cards)
    return MAIN_OPEN_RE.sub(lambda m: f"{m.group(0)}\n{brief}", html, count=1)


MARK_SVG = (
    '<svg viewBox="-44 -44 88 88" aria-hidden="true">'
    '<ellipse rx="38" ry="14" transform="rotate(-28)" fill="none" stroke="#7aa8ff" stroke-width="6"/>'
    '<circle r="12" fill="#eef3ff"/>'
    '<circle cx="31" cy="-18" r="7" fill="#ffb547"/>'
    "</svg>"
)


def asset_url(prefix: str, name: str) -> str:
    """Asset URL with a content hash, so browsers fetch a fresh copy after a change."""
    digest = hashlib.sha1((ROOT_DIR / "assets" / name).read_bytes()).hexdigest()[:8]
    return f"{prefix}assets/{name}?v={digest}"


def tool_dir(item: Dict[str, Any]) -> str:
    return item["href"].split("/", 1)[0]


def build_head(prefix: str, accent: str, news: bool) -> str:
    if news:
        css_url = asset_url(prefix, "orbital-news.css")
        js_url = asset_url(prefix, "orbital-news.js")
        news_links = (
            f'<link rel="stylesheet" href="{css_url}">\n'
            f'<script src="{js_url}" defer></script>\n'
        )
    else:
        news_links = (
            f'<link rel="stylesheet" href="{asset_url(prefix, "orbital-base.css")}">\n'
            f'<script src="{asset_url(prefix, "orbital-base.js")}" defer></script>\n'
        )
    shell_css_url = asset_url(prefix, "orbital-shell.css")
    return f"""{HEAD_START}
<style>:root{{--orb-accent:{accent}}}</style>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Oswald:wght@300;400;500&family=Zen+Kaku+Gothic+New:wght@400;500&display=swap">
<link rel="stylesheet" href="{shell_css_url}">
{news_links}{HEAD_END}"""


def build_body(prefix: str, groups: List[Dict[str, Any]], current: Tuple[Dict[str, Any], Dict[str, Any]]) -> str:
    cur_group, cur_item = current
    panel = []
    for group in groups:
        items = []
        for item in group["items"]:
            current_attr = ' aria-current="page"' if item is cur_item else ""
            items.append(
                f'<a class="orb-item" href="{prefix}{escape(item["href"])}"{current_attr}>'
                f'<span class="orb-code">{escape(item["code"])}</span>'
                f'<span class="orb-name">{escape(item["title"])}</span></a>'
            )
        panel.append(
            f'<div class="orb-group" style="--orb-accent:{group["accent"]}">'
            f'<p class="orb-group-head">{escape(group["name"])}</p>'
            f'<div class="orb-list">{"".join(items)}</div></div>'
        )
    return f"""{BODY_START}
<nav class="orb-shell" aria-label="{SITE_TITLE}">
  <a class="orb-home" href="{prefix}index.html" title="{SITE_TITLE} トップへ">{MARK_SVG}<span class="orb-word">{SITE_TITLE}</span></a>
  <span class="orb-sep" aria-hidden="true">/</span>
  <span class="orb-current" style="--orb-accent:{cur_group['accent']}"><span class="orb-code">{escape(cur_item['code'])}</span><span class="orb-name">{escape(cur_item['title'])}</span></span>
  <details class="orb-switch">
    <summary><span><span class="orb-label-long">ツールを</span>切り替え</span></summary>
    <div class="orb-panel">{"".join(panel)}</div>
  </details>
</nav>
<script>(function(){{var d=document.querySelector('.orb-switch');if(!d)return;document.addEventListener('click',function(e){{if(d.open&&!d.contains(e.target))d.open=false;}});document.addEventListener('keydown',function(e){{if(e.key==='Escape'&&d.open){{d.open=false;d.querySelector('summary').focus();}}}});}})();</script>
{BODY_END}"""


def apply(html: str, head: str, body: str) -> Optional[str]:
    html = BLOCK_RE.sub("", html)
    if not HEAD_CLOSE_RE.search(html) or not BODY_OPEN_RE.search(html):
        return None
    html = HEAD_CLOSE_RE.sub(lambda m: f"{head}\n{m.group(0)}", html, count=1)
    html = BODY_OPEN_RE.sub(lambda m: f"{m.group(0)}\n{body}", html, count=1)
    return html


def main() -> None:
    groups = get_groups()
    done = skipped = 0
    for group in groups:
        for item in group["items"]:
            out_dir = ROOT_DIR / tool_dir(item) / "output"
            if not out_dir.is_dir():
                continue
            news = tool_dir(item) in NEWS_TOOLS
            head = build_head("../../", group["accent"], news)
            body = build_body("../../", groups, (group, item))
            for page in sorted(out_dir.glob("*.html")):
                text = page.read_text(encoding="utf-8")
                new = apply(text, head, body)
                if new is not None:
                    new = strip_ui_emoji(new) if news else strip_generic_emoji(new)
                    if news and page.name == "index.html":
                        new = add_brief(new)
                    new = tag_tool(new, tool_dir(item))
                if new is None:
                    skipped += 1
                    print(f"skip (no <head>/<body>): {page.relative_to(ROOT_DIR)}")
                    continue
                if new != text:
                    page.write_text(new, encoding="utf-8")
                done += 1
    print(f"ORBITAL shell applied: {done} pages, skipped {skipped}")


if __name__ == "__main__":
    main()
