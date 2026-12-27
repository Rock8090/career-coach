#!/usr/bin/env python3
"""Career Coach engine. Claude asks, researches and marks; this does the sums.

Commands that take data read JSON from a file, or from standard input with `-`.
"""

import argparse
import json
import sys
from datetime import date, timedelta
from pathlib import Path

from coachlib import (areas, calendar_file, dashboard, jobs, planner, progress, report, rules,
                      skills, store)
from coachlib.store import CoachError


def read_json(source):
    try:
        text = sys.stdin.read() if source == "-" else Path(source).read_text(encoding="utf-8")
        return json.loads(text)
    except OSError as err:
        raise CoachError(f"Cannot read {source}: {err.strerror}.") from err
    except json.JSONDecodeError as err:
        raise CoachError(f"The input is not valid JSON: {err}.") from err


def parser():
    top = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    top.add_argument("--dir", default="career-coach-data", help="folder that holds the coaching data")
    top.add_argument("--today", type=date.fromisoformat, default=None, help="pretend today is this date")
    top.add_argument("--json", action="store_true", help="print JSON instead of Markdown")
    sub = top.add_subparsers(dest="command", required=True)

    def add(name, text, *args):
        cmd = sub.add_parser(name, help=text)
        for flags, options in args:
            cmd.add_argument(*flags, **options)

    data = (["file"], {"help": "JSON file, or - for standard input"})
    minutes = (["--minutes"], {"type": int, "help": "minutes it really took"})
    note = (["--note"], {"default": ""})
    add("init", "start a coaching file")
    add("status", "where things stand and what to do next")
    add("profile", "save the background", data)
    add("areas", "score and rank career areas", data)
    add("goal", "save the target role, deadline and study time", data)
    add("skills", "save the skill map for the role", data)
    add("feasibility", "check whether the deadline is realistic")
    add("test", "record a marked test or mock", data)
    add("plan", "build or rebuild the dated plan",
        (["--start"], {"type": date.fromisoformat}), (["--allow-untested"], {"action": "store_true"}))
    add("today", "today's tasks")
    add("week", "the next seven days")
    add("done", "finish a task", (["task"], {}), minutes, note)
    add("skip", "skip a task", (["task"], {}), note)
    add("asset", "mark application material as 0, 0.5 or 1",
        (["name"], {"choices": sorted(rules.ASSETS)}), (["value"], {"type": float, "choices": [0, 0.5, 1]}))
    add("readiness", "score out of 100 and what is missing")
    add("review", "weekly review with a forecast")
    add("job", "add or update a job application", data)
    add("story", "add or update an interview story", data)
    add("offers", "compare job offers", data)
    add("dashboard", "write dashboard.html")
    add("calendar", "write plan.ics for a calendar app")
    return top


def run(args):
    """Carry out one command. Returns (data, Markdown)."""
    today, folder, cmd = args.today or date.today(), args.dir, args.command
    if cmd == "init":
        if store.state_path(folder).exists():
            raise CoachError(f"{store.state_path(folder)} already exists. Use `status` to continue.")
        store.save(folder, store.new_state(today))
        return {"folder": folder}, f"Created {store.state_path(folder)}."
    if cmd == "offers":
        result = jobs.compare_offers(read_json(args.file))
        return result, report.offers(result)

    state, change = store.load(folder), True
    if cmd == "status":
        change = False
        step, why = progress.next_step(state, today)
        ready = progress.readiness(state) if state["skills"] else None
        goal = state["goal"]
        result = {"next": step, "why": why, "goal": goal, "readiness": ready, "stories": len(state.get("stories", [])),
                  "jobs": state.get("jobs", []), "plan": state["plan"], "skills": state["skills"],
                  "overdue": len(progress.overdue(state, today))}
        lines = [f"**Goal:** {goal['role']} by {goal['deadline']}." if goal else "**Goal:** not set yet."]
        lines += [report.readiness(ready)] if ready else []
        text = "\n\n".join(lines + [f"**Next:** `{step}`. {why}"])
    elif cmd == "profile":
        raw = read_json(args.file)
        store.need(raw, "education", "experience", "skills", where="profile")
        state["profile"] = result = raw
        text = "Background saved."
    elif cmd == "areas":
        areas.set_areas(state, read_json(args.file), today)
        result = areas.ranked(state, today)
        text = report.areas(result)
    elif cmd == "goal":
        planner.set_goal(state, read_json(args.file), today)
        result, text = state["goal"], f"Goal saved: {state['goal']['role']} by {state['goal']['deadline']}."
    elif cmd == "skills":
        skills.set_skills(state, read_json(args.file))
        result, text = state["skills"], f"{len(state['skills'])} skills saved."
    elif cmd == "feasibility":
        change = False
        if not state["goal"] or not state["skills"]:
            raise CoachError("Set a goal and a skill map first.")
        result = planner.feasibility(state, today)
        text = report.fit(result)
    elif cmd == "test":
        result = skills.record_test(state, read_json(args.file), today)
        progress.log_readiness(state, today)
        text = report.test(result)
    elif cmd == "plan":
        result = planner.build(state, args.start or today, args.allow_untested)
        progress.log_readiness(state, today)
        text = report.fit(result) + "\n\n" + report.roadmap(state)
    elif cmd == "today":
        change = False
        found, late = progress.tasks_on(state, today, today), progress.overdue(state, today)
        due = jobs.jobs_due(state, today)
        result = {"tasks": found, "overdue": late, "jobs": due}
        text = report.tasks(found, late, today, due)
    elif cmd == "week":
        change = False
        result = progress.tasks_on(state, today, today + timedelta(6))
        text = report.week(result, today)
    elif cmd in ("done", "skip"):
        status = "done" if cmd == "done" else "skipped"
        result = progress.close_task(state, args.task, status, today, getattr(args, "minutes", None), args.note)
        text = f"{result['id']} {status}: {result['title']}."
    elif cmd == "asset":
        state["assets"][args.name] = args.value
        result, text = state["assets"], f"{rules.ASSETS[args.name]}: {args.value:g}."
    elif cmd == "readiness":
        progress.log_readiness(state, today)
        result = progress.readiness(state)
        text = report.readiness(result)
    elif cmd == "review":
        progress.log_readiness(state, today)
        result = progress.review(state, today)
        text = report.review(result)
    elif cmd == "job":
        result = jobs.upsert_job(state, read_json(args.file), today)
        text = f"{result['company']}, {result['role']}: {result['stage']}."
    elif cmd == "story":
        result = jobs.upsert_story(state, read_json(args.file))
        text = f"Story saved: {result['title']}."
    else:
        change = False
        name = "dashboard.html" if cmd == "dashboard" else "plan.ics"
        content = dashboard.build(state, today) if cmd == "dashboard" else calendar_file.build(state)
        path = Path(folder) / name
        path.write_bytes(content.encode("utf-8"))
        result, text = {"file": str(path)}, f"Wrote {path}."
    if change:
        store.save(folder, state)
    return result, text


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        result, text = run(args)
    except CoachError as err:
        print(f"Error: {err}", file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2, ensure_ascii=False) if args.json else text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
