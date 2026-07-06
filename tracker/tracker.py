"""
Study Tracker — Phase 1: Python Basics & Functions
Run this script any time to see your progress and mark items as done.

Usage:
    python tracker.py              → show dashboard
    python tracker.py lesson  <id> → mark a lesson as done
    python tracker.py assign  <id> <score> → mark an assignment as done
"""

import json
import sys
from datetime import date
from pathlib import Path

DATA_FILE = Path(__file__).parent / "progress.json"

STATUS_ICON = {"pending": "⬜", "done": "✅"}


# ── helpers ──────────────────────────────────────────────────────────────────

def load() -> dict:
    with open(DATA_FILE, encoding="utf-8") as f:
        return json.load(f)


def save(data: dict) -> None:
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def bar(done: int, total: int, width: int = 20) -> str:
    filled = round(width * done / total) if total else 0
    return "█" * filled + "░" * (width - filled)


# ── display ──────────────────────────────────────────────────────────────────

def show_dashboard(data: dict) -> None:
    lessons     = data["lessons"]
    assignments = data["assignments"]

    done_l = sum(1 for l in lessons     if l["status"] == "done")
    done_a = sum(1 for a in assignments if a["status"] == "done")

    print(f"\n{'═' * 52}")
    print(f"  📚  Study Tracker — {data['phase']}")
    print(f"  👤  Student : {data['student']}")
    print(f"  📅  Started : {data['started']}")
    print(f"{'═' * 52}")

    # ── Lessons ──────────────────────────────────────────────
    print(f"\n  LESSONS  [{done_l}/{len(lessons)}]  {bar(done_l, len(lessons))}")
    for l in lessons:
        icon = STATUS_ICON.get(l["status"], "⬜")
        note = f"  ✔ {l['completed_at']}" if l["status"] == "done" else ""
        print(f"    {icon}  {l['id']:02d}. {l['title']}{note}")

    # ── Assignments ──────────────────────────────────────────
    print(f"\n  ASSIGNMENTS  [{done_a}/{len(assignments)}]  {bar(done_a, len(assignments))}")
    for a in assignments:
        icon  = STATUS_ICON.get(a["status"], "⬜")
        score = f"  — Score: {a['score']}" if a["score"] is not None else ""
        note  = f"  ✔ {a['completed_at']}" if a["status"] == "done" else ""
        print(f"    {icon}  {a['id']:02d}. {a['title']}{score}{note}")

    # ── Overall ──────────────────────────────────────────────
    total_done  = done_l + done_a
    total_items = len(lessons) + len(assignments)
    pct = round(100 * total_done / total_items) if total_items else 0
    print(f"\n  Overall progress: {pct}%  {bar(total_done, total_items)}")
    print(f"{'═' * 52}\n")


# ── mark done ────────────────────────────────────────────────────────────────

def mark_lesson(data: dict, lesson_id: int) -> None:
    for l in data["lessons"]:
        if l["id"] == lesson_id:
            l["status"]       = "done"
            l["completed_at"] = str(date.today())
            save(data)
            print(f"✅  Lesson {lesson_id} '{l['title']}' marked as done!")
            return
    print(f"❌  Lesson {lesson_id} not found.")


def mark_assignment(data: dict, assign_id: int, score=None) -> None:
    for a in data["assignments"]:
        if a["id"] == assign_id:
            a["status"]       = "done"
            a["completed_at"] = str(date.today())
            if score is not None:
                a["score"] = score
            save(data)
            print(f"✅  Assignment {assign_id} '{a['title']}' marked as done!")
            return
    print(f"❌  Assignment {assign_id} not found.")


# ── main ─────────────────────────────────────────────────────────────────────

def main() -> None:
    data = load()
    args = sys.argv[1:]

    if not args:
        show_dashboard(data)
        return

    cmd = args[0].lower()

    if cmd == "lesson" and len(args) >= 2:
        mark_lesson(data, int(args[1]))
        show_dashboard(data)

    elif cmd in ("assign", "assignment") and len(args) >= 2:
        score = args[2] if len(args) >= 3 else None
        mark_assignment(data, int(args[1]), score)
        show_dashboard(data)

    else:
        print(__doc__)


if __name__ == "__main__":
    main()
