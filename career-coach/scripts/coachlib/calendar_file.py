"""Export open tasks as an .ics calendar."""

from collections import defaultdict
from datetime import timedelta

from .store import day


def escape(text):
    return (text.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n"))


def fold(line):
    """Calendar lines may hold 75 bytes; longer ones continue after a space."""
    parts, current = [], b""
    for char in line:
        data = char.encode()
        if len(current) + len(data) > 73:
            parts.append(current.decode())
            current = b""
        current += data
    return "\r\n ".join(parts + [current.decode()])


def build(state):
    days = defaultdict(list)
    for task in state["tasks"]:
        if task["status"] == "todo":
            days[task["date"]].append(task)
    stamp = (state["plan"] or {}).get("built", state["created"]).replace("-", "") + "T000000Z"
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//career-coach//plan//EN"]
    for when, tasks in sorted(days.items()):
        start = day(when)
        total = sum(t["minutes"] for t in tasks)
        body = "\n".join(f"{t['id']} {t['title']} ({t['minutes']} min)" for t in tasks)
        lines += ["BEGIN:VEVENT", f"UID:career-coach-{when}@local", f"DTSTAMP:{stamp}",
                  f"DTSTART;VALUE=DATE:{start:%Y%m%d}",
                  f"DTEND;VALUE=DATE:{start + timedelta(1):%Y%m%d}",
                  f"SUMMARY:Career Coach: {len(tasks)} tasks\\, {total} min",
                  f"DESCRIPTION:{escape(body)}", "END:VEVENT"]
    return "\r\n".join(fold(line) for line in lines + ["END:VCALENDAR"]) + "\r\n"
