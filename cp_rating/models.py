"""Shared data types."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Callable, Sequence

# Accepted input formats. Both platforms historically used different ones,
# so we read either and always write back the platform's original format.
DATE_FORMATS = (
    "%Y-%m-%d %H:%M:%S",
    "%Y/%m/%d %H:%M:%S",
    "%Y-%m-%d %H:%M",
    "%Y/%m/%d %H:%M",
    "%Y-%m-%d",
    "%Y/%m/%d",
)


def parse_date(text: str) -> datetime:
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(text.strip(), fmt)
        except ValueError:
            continue
    raise ValueError(f"Unrecognised date: {text!r} (use YYYY-MM-DD HH:MM:SS)")


@dataclass(frozen=True)
class Zone:
    low: int
    high: int
    color: str
    label: str


@dataclass
class Contest:
    id: str
    name: str
    tag: str            # series / division, used for filter chips (ABC, ARC, Div.2 ...)
    url: str
    date: datetime
    perf: int
    rated: bool = True
    rating: int | None = None   # filled in by Platform.compute()


@dataclass
class Platform:
    key: str
    title: str
    zones: Sequence[Zone]
    rating_fn: Callable[[list[int]], int]
    log_file: str
    accent: str
    extra: dict = field(default_factory=dict)

    def color(self, value: int | None) -> str:
        if value is None:
            return "#9ca3af"
        for z in self.zones:
            if z.low <= value < z.high:
                return z.color
        return self.zones[-1].color if value >= self.zones[-1].high else self.zones[0].color

    def compute(self, contests: list[Contest]) -> list[Contest]:
        """Sort chronologically and fill in the rating after each contest."""
        contests = sorted(contests, key=lambda c: c.date)
        rated_perfs: list[int] = []
        current: int | None = None
        for c in contests:
            if c.rated:
                rated_perfs.append(c.perf)
                current = self.rating_fn(rated_perfs)
            c.rating = current
        return contests
