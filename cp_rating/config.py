"""User settings."""

# Date ranges (inclusive) highlighted on every chart and table.
# Optional "icon" (e.g. an emoji) is shown before the label.
# Contests inside a range are dimmed; if a range has no contests,
# an empty hatched slot is inserted at its place on the timeline.
PERIODS = [
    {"start": "2025-10-27", "end": "2027-04-26", "label": "군 복무"},
]

# Window for the "Performance distribution" block: contests in the last
# `days` days; if fewer than `min_in_window`, fall back to the last
# `fallback_count` contests.
RECENT = {"days": 30, "min_in_window": 3, "fallback_count": 10}
