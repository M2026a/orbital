"""Inject the shared ORBITAL header into every tool page.

Runs after the tools have generated their HTML (see .github/workflows/run.yml).
It only adds a header bar and a stylesheet link; the tools' own content and
extraction logic are left untouched. Safe to run repeatedly.
"""
from __future__ import annotations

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

MARK_SVG = (
    '<svg viewBox="-44 -44 88 88" aria-hidden="true">'
    '<ellipse rx="38" ry="14" transform="rotate(-28)" fill="none" stroke="#7aa8ff" stroke-width="6"/>'
    '<circle r="12" fill="#eef3ff"/>'
    '<circle cx="31" cy="-18" r="7" fill="#ffb547"/>'
    "</svg>"
)


def tool_dir(item: Dict[str, Any]) -> str:
    return item["href"].split("/", 1)[0]


def build_head(prefix: str) -> str:
    return f"""{HEAD_START}
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Oswald:wght@400;500&family=Zen+Kaku+Gothic+New:wght@400;500&display=swap">
<link rel="stylesheet" href="{prefix}assets/orbital-shell.css">
{HEAD_END}"""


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
    head = build_head("../../")
    done = skipped = 0
    for group in groups:
        for item in group["items"]:
            out_dir = ROOT_DIR / tool_dir(item) / "output"
            if not out_dir.is_dir():
                continue
            body = build_body("../../", groups, (group, item))
            for page in sorted(out_dir.glob("*.html")):
                text = page.read_text(encoding="utf-8")
                new = apply(text, head, body)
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
