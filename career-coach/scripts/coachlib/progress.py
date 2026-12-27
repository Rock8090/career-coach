"""Readiness score, day view, weekly review and the next step to take."""

from datetime import timedelta
from math import ceil

from . import rules
from .planner import WEEKDAYS, feasibility
from .skills import level, minutes_left, pace, untested
from .store import CoachError, day

MOCK_KINDS = ("quiz", "technical", "behavioural", "mixed")
CLOSING_KINDS = ("mock", "checkpoint")


def mocks(state):
    return [t for t in state["tests"] if t["kind"] in MOCK_KINDS]


def readiness(state):
    """Score out of 100. Anything not yet tested counts as zero."""
    top = bottom = 0.0
    for skill in state["skills"]:
        weight = skill["weight"] * (rules.CRITICAL_BOOST if skill["critical"] else 1)
        top += weight * min(1, (skill["current"] or 0) / skill["required"])
        bottom += weight
    recent = [t["score"] for t in mocks(state)[-3:]]
    parts = {
        "skills": top / bottom * 100 if bottom else 0,
        "mocks": sum(recent) / len(recent) if recent else 0,
        "assets": sum(state["assets"].get(a, 0) for a in rules.ASSETS) / len(rules.ASSETS) * 100,
    }
    total = sum(parts[p] * w for p, w in rules.READINESS_WEIGHTS.items()) / 100

    blockers = []
    if untested(state):
        blockers.append("Not yet tested: " + ", ".join(s["name"] for s in untested(state)))
    for skill in state["skills"]:
        if skill["critical"] and skill["current"] is not None \
                and skill["current"] < skill["required"] - rules.CRITICAL_SLACK:
            blockers.append(f"{skill['name']} is at {skill['current']:g} and needs {skill['required']:g}")
    last = [t["score"] for t in mocks(state)[-rules.READY_MOCK_COUNT:]]
    if len(last) < rules.READY_MOCK_COUNT:
        blockers.append(f"Take at least {rules.READY_MOCK_COUNT} mocks (taken: {len(last)})")
    elif sum(last) / len(last) < rules.READY_MOCK:
        blockers.append(f"Last {len(last)} mocks average {sum(last) / len(last):.0f}; aim for {rules.READY_MOCK}")
    if total < rules.READY_SCORE:
        blockers.append(f"Overall score is {total:.0f}; aim for {rules.READY_SCORE}")
    band = ("ready" if not blockers else "nearly there" if total >= 65
            else "building" if total >= 40 else "early days")
    return {"score": round(total), "band": band, "blockers": blockers,
            "parts": {p: round(v) for p, v in parts.items()}}


def log_readiness(state, today):
    entry = {"date": today.isoformat(), "score": readiness(state)["score"]}
    log = [e for e in state["readiness_log"] if e["date"] != entry["date"]]
    state["readiness_log"] = sorted(log + [entry], key=lambda e: e["date"])


def find_task(state, task_id):
    for task in state["tasks"]:
        if task["id"].lower() == task_id.lower():
            return task
    raise CoachError(f"There is no task {task_id}.")


def close_task(state, task_id, status, today, minutes=None, note=""):
    task = find_task(state, task_id)
    if minutes is not None and not 0 < minutes <= 1440:
        raise CoachError("Minutes must be between 1 and 1440.")
    if status == "done" and task["kind"] in CLOSING_KINDS:
        tested = any(t["date"] >= task["date"] or t["date"] == today.isoformat() for t in state["tests"]
                     if task["kind"] == "mock" and t["kind"] in MOCK_KINDS
                     or task["kind"] == "checkpoint" and any(i["skill"] == task["skill"] for i in t["items"]))
        if not tested:
            raise CoachError(f"{task['id']} is a test. Record its result first, then mark it done.")
    task.update(status=status, actual=minutes, note=note, done_on=today.isoformat())
    return task


def overdue(state, today):
    return [t for t in state["tasks"] if t["status"] == "todo" and t["date"] < today.isoformat()]


def tasks_on(state, start, end):
    return [t for t in state["tasks"] if start.isoformat() <= t["date"] <= end.isoformat()]


def review(state, today):
    """Compare the last seven days with the plan and forecast the finish."""
    if not state["plan"]:
        raise CoachError("There is no plan to review yet.")
    goal, deadline = state["goal"], day(state["goal"]["deadline"])
    # Today only counts for what is already closed; the day may not be over.
    week = [t for t in tasks_on(state, today - timedelta(6), today)
            if t["date"] < today.isoformat() or t["status"] != "todo"]
    planned = sum(t["minutes"] for t in week)
    done = sum(t["actual"] or t["minutes"] for t in state["tasks"] if t["status"] == "done"
               and (today - timedelta(6)).isoformat() <= t["done_on"] <= today.isoformat())
    finished = [t for t in week if t["status"] == "done"]
    left = sum(minutes_left(state, s) for s in state["skills"] if level(s) < s["required"])

    started = min((day(t["date"]) for t in state["tasks"]), default=today)
    span = min(14, (today - started).days + 1)
    recent = sum(t["actual"] or t["minutes"] for t in state["tasks"] if t["status"] == "done"
                 and t["skill"] and t["done_on"] > (today - timedelta(span)).isoformat())
    finish = None
    if span >= 5 and recent and left:
        finish = today + timedelta(ceil(left / (recent / span)))
    report = {
        "planned_minutes": planned, "done_minutes": done,
        "tasks_done": len(finished), "tasks_planned": len(week),
        "overdue": len(overdue(state, today)), "pace": pace(state),
        "study_hours_left": round(left / 60, 1), "days_left": (deadline - today).days,
        "forecast_finish": finish.isoformat() if finish else None,
        "readiness": readiness(state), "tests_this_week":
            [{"title": t["title"], "score": t["score"]} for t in state["tests"]
             if t["date"] >= (today - timedelta(6)).isoformat()],
    }
    if deadline > today and any(WEEKDAYS[(today + timedelta(n)).weekday()] in goal["study_days"]
                                for n in range((deadline - today).days)):
        report["feasibility"] = feasibility(state, today)
    share = done / planned if planned else 1
    late = finish and finish > day(state["plan"]["final_start"])
    if share < 0.5:
        report["advice"] = "Less than half the planned time was done. Cut weekly hours to what is real, then replan."
    elif late:
        report["advice"] = ("At the speed of the last two weeks, the study finishes after the final stretch "
                            "begins. Study more hours than that, drop something, or move the date.")
    elif report["overdue"]:
        report["advice"] = "Replan to spread the missed tasks over the days left."
    else:
        report["advice"] = "On track. Keep the plan and take the next checkpoint."
    return report


def next_step(state, today):
    """The one thing to do now, as (skill to use, reason)."""
    if not state["profile"]:
        return "discover", "Start with your background."
    if not state["goal"] and not state["areas"]:
        return "discover", "Compare career areas."
    if not state["goal"]:
        return "roadmap", "Pick an area and a deadline."
    if not state["skills"]:
        return "roadmap", "List the skills the role needs."
    if untested(state):
        return "screen", f"{len(untested(state))} skills have not been tested."
    if day(state["goal"]["deadline"]) <= today:
        return "review", "The deadline has arrived. Review the result and set the next goal."
    if not state["plan"]:
        return "plan", "Turn the gaps into dated tasks."
    if len(overdue(state, today)) > 5:
        return "review", f"{len(overdue(state, today))} tasks are overdue."
    if any(t["status"] == "todo" and t["kind"] == "mock" for t in tasks_on(state, today, today)):
        return "mock", "A mock is planned for today."
    return "today", "Work through today's tasks."
