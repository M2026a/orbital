"""Drop articles that are too old for a news list.

Most tools already skip old RSS entries, but some paths (official newsroom
scrapers, legacy fetchers) let through posts that are months or years old.
This runs once after collection; it only removes items, it never changes them.
Items without a date are kept.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

MAX_AGE_DAYS = 30


def drop_stale(items: list, max_days: int = MAX_AGE_DAYS) -> list:
    cutoff = datetime.now(timezone.utc) - timedelta(days=max_days)
    kept = []
    for item in items:
        raw = (item.get("pub_dt") or "") if isinstance(item, dict) else ""
        try:
            dt = datetime.fromisoformat(str(raw).replace("Z", "+00:00")) if raw else None
        except ValueError:
            dt = None
        if dt is not None and dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone(timedelta(hours=9)))  # tools store JST
        if dt is not None and dt < cutoff:
            continue
        kept.append(item)
    removed = len(items) - len(kept)
    if removed:
        print(f"  ORBITAL: {max_days}日より古い記事を {removed} 件除外しました", flush=True)
    return kept
