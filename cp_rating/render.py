"""Turn computed contests into a single self-contained HTML page.

Several profiles (e.g. AtCoder + Codeforces) can go into one page; each
becomes a tab.
"""
from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path

from .config import PERIODS, RECENT
from .models import Contest, Platform

TEMPLATE = Path(__file__).with_name("template.html")

NOTES = {
    "atcoder": "Ratings recomputed from virtual performances with AtCoder's official formula.",
    "codeforces": "Ratings are an approximation (decayed average of virtual performances), "
                  "not Codeforces' official Elo.",
}
BIG_TAG = {"atcoder": "ARC", "codeforces": None}   # tag drawn with a larger marker

Profile = tuple[Platform, str, list[Contest]]


def _profile_data(platform: Platform, handle: str, contests: list[Contest]) -> dict:
    entries, prev = [], None
    for c in contests:
        delta = None if prev is None or c.rating is None else c.rating - prev
        entries.append({
            "id": c.id, "name": c.name, "tag": c.tag, "url": c.url,
            "date": c.date.isoformat(), "perf": c.perf, "rated": c.rated,
            "rating": c.rating, "delta": delta,
        })
        if c.rating is not None:
            prev = c.rating
    return {
        "key": platform.key,
        "platform": platform.title,
        "accent": platform.accent,
        "handle": handle,
        "zones": [asdict(z) for z in platform.zones],
        "entries": entries,
        "big_tag": BIG_TAG.get(platform.key),
        "note": NOTES.get(platform.key, ""),
        "periods": PERIODS,
        "recent": RECENT,
    }


def to_html(profiles: list[Profile]) -> str:
    data = {"profiles": [_profile_data(*p) for p in profiles]}
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    first_platform, first_handle, _ = profiles[0]
    return (TEMPLATE.read_text(encoding="utf-8")
            .replace("__TITLE__", f"{first_handle} · Ratings")
            .replace("__ACCENT__", first_platform.accent)
            .replace("__DATA__", payload))
