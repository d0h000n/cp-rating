"""Read / write the local JSON logs (same files and schema as the old scripts)."""
from __future__ import annotations

import json
from pathlib import Path


# Folder layout used by the project repo: <data>/AtCoder/log.json, <data>/Codeforces/log.json
FOLDERS = {
    ".atcoder_virtual_log.json": "AtCoder",
    ".codeforces_virtual_log.json": "Codeforces",
}
DATA_DIR: Path | None = None   # set by --data


def log_path(filename: str) -> Path:
    """Where a platform's log lives, first match wins:
    1. <--data>/<Platform>/log.json   2. ./<Platform>/log.json   3. ~/<old dotfile>
    """
    folder = FOLDERS.get(filename)
    if folder:
        for base in ([DATA_DIR] if DATA_DIR else []) + [Path.cwd()]:
            cand = base / folder / "log.json"
            if cand.exists():
                return cand
        if DATA_DIR:                       # explicit dir but no file yet → create there
            (DATA_DIR / folder).mkdir(parents=True, exist_ok=True)
            return DATA_DIR / folder / "log.json"
    return Path.home() / filename


def load(filename: str) -> dict[str, list[dict]]:
    path = log_path(filename)
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as e:
        raise SystemExit(f"[ERROR] Could not read {path}: {e}")


def save(filename: str, data: dict) -> Path:
    path = log_path(filename)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    return path


def append(filename: str, user: str, record: dict) -> bool:
    """Append a record unless the same contest_id is already logged. Returns True if added."""
    data = load(filename)
    records = data.setdefault(user, [])
    if any(str(r["contest_id"]) == str(record["contest_id"]) for r in records):
        return False
    records.append(record)
    save(filename, data)
    return True
