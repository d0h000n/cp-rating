"""
cp-rating — AtCoder / Codeforces virtual-contest rating tracker.

  python -m cp_rating show ac:dohoon cf:KimDohoon          # one page, two tabs
  python -m cp_rating show ac:dohoon cf:KimDohoon -o ~/site/ --no-open
  python -m cp_rating show atcoder dohoon                   # single platform
  python -m cp_rating add  atcoder dohoon arc192 1834 "2025-05-25 10:05"
  python -m cp_rating add  codeforces KimDohoon 2112 2365 "2025-07-10 14:21" --name "Edu #180"
"""
from __future__ import annotations

import argparse
import sys
import webbrowser
from pathlib import Path

from . import atcoder, codeforces, storage
from .render import to_html

PLATFORMS = {"atcoder": atcoder, "codeforces": codeforces,
             "ac": atcoder, "cf": codeforces}


def _parse_targets(targets: list[str]) -> list[tuple]:
    """Accept `ac:dohoon cf:KimDohoon` or the old two-word form `atcoder dohoon`."""
    if len(targets) == 2 and ":" not in targets[0] and targets[0] in PLATFORMS:
        targets = [f"{targets[0]}:{targets[1]}"]
    pairs = []
    for t in targets:
        plat, sep, handle = t.partition(":")
        if not sep or plat not in PLATFORMS or not handle:
            sys.exit(f"[ERROR] '{t}' — use platform:handle, e.g. ac:dohoon or cf:KimDohoon")
        pairs.append((PLATFORMS[plat], handle))
    return pairs


def cmd_show(args) -> None:
    profiles = []
    for mod, handle in _parse_targets(args.targets):
        contests = mod.load(handle)
        if not contests:
            print(f"[WARN] No records for '{handle}' on {mod.PLATFORM.title} — tab skipped.")
            continue
        profiles.append((mod.PLATFORM, handle, contests))
        print(f"{mod.PLATFORM.title} · {handle}: {len(contests)} contests, rating {contests[-1].rating}")
    if not profiles:
        sys.exit("[ERROR] Nothing to render.")

    default = (f"{profiles[0][0].key}_{profiles[0][1]}.html" if len(profiles) == 1
               else "ratings.html")
    out = Path(args.output or default).expanduser().resolve()
    if out.is_dir() or out.suffix.lower() != ".html":
        out.mkdir(parents=True, exist_ok=True)
        out = out / default
    out.write_text(to_html(profiles), encoding="utf-8")
    print(f"Saved → {out}")
    if not args.no_open:
        webbrowser.open(out.as_uri())


def cmd_add(args) -> None:
    mod = PLATFORMS[args.platform]
    try:
        msg = mod.add(args.handle, args.contest, int(args.perf), args.date,
                      name=args.name, unrated=args.unrated)
    except ValueError as e:
        sys.exit(f"[ERROR] {e}")
    print(msg)


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(prog="cp_rating", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("show", help="Build the rating page (one tab per platform)")
    s.add_argument("targets", nargs="+", metavar="PLATFORM:HANDLE",
                   help="e.g. ac:dohoon cf:KimDohoon")
    s.add_argument("-o", "--output", help="Output .html path or directory")
    s.add_argument("--no-open", action="store_true", help="Don't open the browser")
    s.set_defaults(func=cmd_show)

    a = sub.add_parser("add", help="Log a virtual contest result")
    a.add_argument("platform", choices=PLATFORMS)
    a.add_argument("handle")
    a.add_argument("contest", help="abc350 / arc160 (AtCoder) or numeric id (Codeforces)")
    a.add_argument("perf", help="Performance")
    a.add_argument("date", help='"YYYY-MM-DD HH:MM[:SS]"')
    a.add_argument("--name", help='Codeforces display name, e.g. "Div.2 #1025"')
    a.add_argument("--unrated", action="store_true", help="Codeforces: no rating change")
    a.set_defaults(func=cmd_add)

    for p in (s, a):
        p.add_argument("--data", metavar="DIR",
                       help="Folder containing AtCoder/log.json and Codeforces/log.json "
                            "(default: current folder, then the old ~/.*_virtual_log.json)")

    args = ap.parse_args(argv)
    if args.data:
        storage.DATA_DIR = Path(args.data).expanduser().resolve()
    args.func(args)


if __name__ == "__main__":
    main()
