import json
import sys
import uuid
from datetime import datetime, timedelta
from pathlib import Path

_APP_DIR = Path(sys.executable).parent if getattr(sys, "frozen", False) else Path(__file__).parent
HISTORY_FILE = _APP_DIR / "cp_history.json"

PERIODS = {"7 дней": 7, "30 дней": 30, "Всё время": None}


def load_history() -> list[dict]:
    if not HISTORY_FILE.exists():
        return []
    try:
        history = json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return []
    return _migrate(history)


def _migrate(history: list[dict]) -> list[dict]:
    # entries saved before "id"/"comment" existed need both fields backfilled,
    # otherwise later code (delete, diary display) breaks on old data.
    changed = False
    for entry in history:
        if "id" not in entry:
            entry["id"] = uuid.uuid4().hex[:8]
            changed = True
        if "comment" not in entry:
            entry["comment"] = ""
            changed = True
    if changed:
        _save(history)
    return history


def _save(history: list[dict]) -> None:
    HISTORY_FILE.write_text(json.dumps(history, ensure_ascii=False, indent=2), encoding="utf-8")


def add_entry(seconds: float, comment: str = "") -> dict:
    history = load_history()
    now = datetime.now()
    entry = {
        "id": uuid.uuid4().hex[:8],
        "date": now.strftime("%Y-%m-%d"),
        "time": now.strftime("%H:%M"),
        "seconds": round(seconds, 1),
        "comment": comment,
    }
    history.append(entry)
    _save(history)
    return entry


def add_entry_on_date(date_str: str, time_str: str, seconds: float, comment: str = "") -> dict:
    """Same as add_entry, but with an explicit date/time — used by the test-data tool
    to backfill history without waiting for real days to pass."""
    history = load_history()
    entry = {
        "id": uuid.uuid4().hex[:8],
        "date": date_str,
        "time": time_str,
        "seconds": round(seconds, 1),
        "comment": comment,
    }
    history.append(entry)
    _save(history)
    return entry


def delete_entries(entry_ids: set[str]) -> None:
    history = [entry for entry in load_history() if entry.get("id") not in entry_ids]
    _save(history)


def update_comment(entry_id: str, comment: str) -> None:
    history = load_history()
    for entry in history:
        if entry["id"] == entry_id:
            entry["comment"] = comment
            break
    _save(history)


def filter_by_period(history: list[dict], period_label: str) -> list[dict]:
    days = PERIODS.get(period_label)
    if days is None:
        return history
    today = datetime.now().strftime("%Y-%m-%d")
    cutoff = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
    return [entry for entry in history if cutoff <= entry["date"] <= today]


def filter_by_range(history: list[dict], start_date: str, end_date: str) -> list[dict]:
    return [entry for entry in history if start_date <= entry["date"] <= end_date]


def best_ever(history: list[dict]) -> dict | None:
    if not history:
        return None
    return max(history, key=lambda entry: entry["seconds"])


def trend(history: list[dict], period_label: str) -> float | None:
    """Difference between this period's average and the equal-length period before it.

    Returns None when there isn't enough history to compare (e.g. "Всё время",
    or no data in the preceding window).
    """
    days = PERIODS.get(period_label)
    if days is None:
        return None

    today = datetime.now().date()
    current_start = today - timedelta(days=days)
    prev_start = current_start - timedelta(days=days)
    prev_end = current_start - timedelta(days=1)

    def avg_in_range(start, end=None):
        values = [
            e["seconds"] for e in history
            if start <= datetime.strptime(e["date"], "%Y-%m-%d").date() <= (end or today)
        ]
        return sum(values) / len(values) if values else None

    current_avg = avg_in_range(current_start)
    previous_avg = avg_in_range(prev_start, prev_end)
    if current_avg is None or previous_avg is None:
        return None
    return current_avg - previous_avg
