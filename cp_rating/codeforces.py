"""Codeforces: approximate rating from virtual performances + record loading.

Codeforces' real rating is Elo-style and can't be derived from performance
alone, so this keeps the original approximation: an exponentially decayed
average of performances (newest weight 1.0, then 0.9, 0.81, ...).
"""
from __future__ import annotations

from . import storage
from .models import Contest, Platform, Zone, parse_date

ZONES = [
    Zone(0,    1200, "#8b8f98", "Newbie"),
    Zone(1200, 1400, "#3a9a4a", "Pupil"),
    Zone(1400, 1600, "#16a29a", "Specialist"),
    Zone(1600, 1900, "#3b63e0", "Expert"),
    Zone(1900, 2100, "#a245c4", "Candidate Master"),
    Zone(2100, 2300, "#ee8a1c", "Master"),
    Zone(2300, 2400, "#ee8a1c", "International Master"),
    Zone(2400, 2600, "#e04848", "Grandmaster"),
    Zone(2600, 3000, "#e04848", "International GM"),
    Zone(3000, 9999, "#b52a2a", "Legendary GM"),
]


def rating(perfs: list[int], decay: float = 0.9, window: int = 100) -> int:
    recent = perfs[-window:]
    weights = [decay ** i for i in range(len(recent))]
    return round(sum(p * w for p, w in zip(reversed(recent), weights)) / sum(weights))


PLATFORM = Platform(
    key="codeforces",
    title="Codeforces",
    zones=ZONES,
    rating_fn=rating,
    log_file=".codeforces_virtual_log.json",
    accent="#1f8acb",
)


def _tag(name: str) -> str:
    # "Div.2 #1025" → "Div.2", "Edu #180" → "Edu"
    head = name.split("#")[0].strip()
    return head or "Other"


def _to_contest(rec: dict) -> Contest:
    cid = str(rec["contest_id"])
    name = rec.get("contest_name") or f"Contest {cid}"
    return Contest(
        id=cid,
        name=name,
        tag=_tag(name),
        url=f"https://codeforces.com/contest/{cid}",
        date=parse_date(rec["date_str"]),
        perf=int(rec["performance"]),
        rated=rec.get("is_rated", True),
    )


def load(user: str) -> list[Contest]:
    return PLATFORM.compute([_to_contest(r) for r in storage.load(PLATFORM.log_file).get(user, [])])


def add(user: str, cid: str, perf: int, date: str, name: str | None = None,
        unrated: bool = False) -> str:
    cid_int = int(cid)
    name = name or f"Contest {cid_int}"
    # Keep `new_rating` in the file so the old script can still read it.
    existing = [c.perf for c in load(user) if c.rated]
    new_rating = rating(existing + ([] if unrated else [perf])) if (existing or not unrated) else 0
    record = {
        "contest_id": cid_int,
        "contest_name": name,
        "performance": perf,
        "new_rating": new_rating,
        "date_str": parse_date(date).strftime("%Y/%m/%d %H:%M:%S"),
        "is_rated": not unrated,
    }
    if not storage.append(PLATFORM.log_file, user, record):
        return f"Contest {cid_int} is already logged — skipped."
    return f"Logged {name} (perf {perf}, rating → {new_rating})."
