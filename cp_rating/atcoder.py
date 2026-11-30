"""AtCoder: official rating formula + record loading."""
from __future__ import annotations

import math
import re

from . import storage
from .models import Contest, Platform, Zone, parse_date

# Virtual records that aren't in the local log. Extend as needed.
MANUAL_HISTORY: dict[str, list[dict]] = {
    "dohoon": [
        {"contest_id": "arc145", "performance": 1163, "date_str": "2023-03-05 10:12:00"},
        {"contest_id": "arc157", "performance": 1760, "date_str": "2023-02-26 10:00:00"},
        {"contest_id": "arc148", "performance": 1840, "date_str": "2023-02-22 10:03:20"},
        {"contest_id": "arc150", "performance": 1599, "date_str": "2023-02-14 10:09:30"},
        {"contest_id": "abc262", "performance": 1973, "date_str": "2023-02-05 10:16:00"},
        {"contest_id": "abc286", "performance": 1583, "date_str": "2023-01-29 10:20:00"},
        {"contest_id": "abc260", "performance": 1671, "date_str": "2023-01-15 10:30:30"},
        {"contest_id": "abc263", "performance": 1639, "date_str": "2023-01-08 10:35:00"},
        {"contest_id": "abc264", "performance": 1165, "date_str": "2023-01-01 10:07:00"},
        {"contest_id": "abc268", "performance": 1192, "date_str": "2022-12-25 10:13:00"},
        {"contest_id": "abc267", "performance": 2048, "date_str": "2022-12-18 10:04:00"},
        {"contest_id": "abc281", "performance": 1740, "date_str": "2022-12-11 10:23:00"},
        {"contest_id": "abc280", "performance": 1984, "date_str": "2022-12-04 10:14:00"},
        {"contest_id": "abc279", "performance": 726,  "date_str": "2022-11-27 10:24:00"},
        {"contest_id": "abc278", "performance": 1338, "date_str": "2022-11-20 10:38:00"},
        {"contest_id": "abc277", "performance": 1580, "date_str": "2022-11-13 10:24:00"},
        {"contest_id": "abc275", "performance": 981,  "date_str": "2022-11-06 10:09:00"},
        {"contest_id": "abc269", "performance": 1361, "date_str": "2022-10-30 11:50:00"},
        {"contest_id": "abc274", "performance": 1671, "date_str": "2022-10-23 10:24:00"},
        {"contest_id": "abc273", "performance": 1158, "date_str": "2022-10-17 00:20:05"},
    ]
}

ZONES = [
    Zone(0,    400,  "#8b8f98", "Gray"),
    Zone(400,  800,  "#9a6a3a", "Brown"),
    Zone(800,  1200, "#3a9a4a", "Green"),
    Zone(1200, 1600, "#16a2b0", "Cyan"),
    Zone(1600, 2000, "#3b63e0", "Blue"),
    Zone(2000, 2400, "#c2a20c", "Yellow"),
    Zone(2400, 2800, "#ee8a1c", "Orange"),
    Zone(2800, 9999, "#e04848", "Red"),
]

_F_INF = math.sqrt(0.81 / 0.19) / 9.0   # limit of F(n) as n → ∞


def _F(n: int) -> float:
    num = math.sqrt(sum(0.81 ** i for i in range(1, n + 1)))
    den = sum(0.9 ** i for i in range(1, n + 1))
    return num / den


def rating(perfs: list[int]) -> int:
    """AtCoder algorithm rating (ver 1.00).

    rating = 800·log2( Σ 2^(perf_i/800)·0.9^i / Σ 0.9^i ) − f(n)
    with newest contest i=1, f(n) the few-contests penalty (f(1)=1200),
    and the < 400 mapping 400 / e^((400−r)/400).
    """
    n = len(perfs)
    if n == 0:
        return 0
    weights = [0.9 ** i for i in range(1, n + 1)]
    g = sum(2 ** (p / 800) * w for p, w in zip(reversed(perfs), weights)) / sum(weights)
    f_n = (_F(n) - _F_INF) / (_F(1) - _F_INF) * 1200
    r = 800 * math.log2(g) - f_n
    if r < 400:
        r = 400 / math.exp((400 - r) / 400)
    return round(r)


PLATFORM = Platform(
    key="atcoder",
    title="AtCoder",
    zones=ZONES,
    rating_fn=rating,
    log_file=".atcoder_virtual_log.json",
    accent="#3b3f48",
)

_ID_RE = re.compile(r"^(abc|arc|agc|ahc)?(\d+)$|^[a-z0-9_]+$")


def validate_id(cid: str) -> str:
    cid = cid.strip().lower()
    if not _ID_RE.match(cid):
        raise ValueError("Contest ID must look like 'abc350' or 'arc160'.")
    return cid


def _to_contest(rec: dict) -> Contest:
    cid = rec["contest_id"]
    m = re.match(r"^([a-z]+)(\d+)$", cid)
    tag = m.group(1).upper() if m else "Other"
    name = f"{tag} {m.group(2)}" if m else cid.upper()
    return Contest(
        id=cid,
        name=name,
        tag=tag,
        url=f"https://atcoder.jp/contests/{cid}/standings/virtual",
        date=parse_date(rec["date_str"]),
        perf=int(rec["performance"]),
    )


def load(user: str) -> list[Contest]:
    seen: set[str] = set()
    contests = []
    for rec in MANUAL_HISTORY.get(user, []) + storage.load(PLATFORM.log_file).get(user, []):
        if rec["contest_id"] in seen:
            continue
        seen.add(rec["contest_id"])
        contests.append(_to_contest(rec))
    return PLATFORM.compute(contests)


def add(user: str, cid: str, perf: int, date: str, **_) -> str:
    cid = validate_id(cid)
    record = {
        "contest_id": cid,
        "performance": perf,
        "is_virtual": True,
        "date_str": parse_date(date).strftime("%Y-%m-%d %H:%M:%S"),
    }
    if not storage.append(PLATFORM.log_file, user, record):
        return f"'{cid}' is already logged — skipped."
    return f"Logged {cid} (perf {perf})."
