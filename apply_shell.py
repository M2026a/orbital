"""Inject the shared ORBITAL header into every tool page.

Runs after the tools have generated their HTML (see .github/workflows/run.yml).
It only adds a header bar and a stylesheet link; the tools' own content and
extraction logic are left untouched. Safe to run repeatedly.
"""
from __future__ import annotations

import hashlib
import re
from html import escape
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from generate_index import ROOT_DIR, SITE_TITLE, get_groups

HEAD_START, HEAD_END = "<!-- ORBITAL-SHELL-HEAD:START -->", "<!-- ORBITAL-SHELL-HEAD:END -->"
BODY_START, BODY_END = "<!-- ORBITAL-SHELL:START -->", "<!-- ORBITAL-SHELL:END -->"
BLOCK_RE = re.compile(
    rf"\s*(?:{re.escape(HEAD_START)}.*?{re.escape(HEAD_END)}|{re.escape(BODY_START)}.*?{re.escape(BODY_END)})",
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
