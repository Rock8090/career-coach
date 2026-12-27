"""Turn a goal, a deadline and measured gaps into dated tasks."""

from datetime import timedelta
from math import ceil

from . import rules
from .skills import level, minutes_left, minutes_needed, pace, untested, work_done
from .store import CoachError, day, need, number, slug

WEEKDAYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
MOCK_ROTATION = [("quiz", "Mock test"), ("technical", "Technical mock interview"),
                 ("behavioural", "Behavioural mock interview"), ("mixed", "Full mock interview")]


CAREER_ROTATION = [
    ("Career task: tailor your CV to one real job advert", "Use the apply skill."),
    ("Career task: write or sharpen two interview stories", "Use the stories skill."),
    ("Career task: improve your LinkedIn, GitHub or research profile", "One visible change."),
    ("Career task: write to three people in your target field", "Personal messages, no mass mail."),
]


def set_goal(state, raw, today):
    need(raw, "role", "deadline", "hours_per_week", "study_days", where="goal")
    deadline = day(raw["deadline"], "deadline")
    if (deadline - today).days < 3:
        raise CoachError("The deadline must be at least three days away.")
    days = [str(d).lower()[:3] for d in raw["study_days"]]
    bad = [d for d in days if d not in WEEKDAYS]
    if bad:
        raise CoachError(f"Unknown study days: {', '.join(bad)}. Use mon to sun.")
    area = slug(raw.get("area", ""))
    if area and area not in {a["id"] for a in state["areas"]}:
        raise CoachError(f"Area {raw['area']!r} is not one of the ranked areas.")
    state["goal"] = {
        "role": raw["role"], "area": area, "deadline": deadline.isoformat(),
        "start": today.isoformat(),
        "hours_per_week": number(raw["hours_per_week"], 1, 80, "hours_per_week"),
        "study_days": sorted(set(days), key=WEEKDAYS.index),
        "days_off": [day(d, "days_off").isoformat() for d in raw.get("days_off", [])],
        "why": raw.get("why", ""),
    }
    state["plan"] = None


def daily_minutes(goal):
    minutes = goal["hours_per_week"] * 60 / len(goal["study_days"])
    if minutes > 720:
        raise CoachError("That is over 12 hours on each study day. Add days or cut hours.")
    return int(minutes // 5 * 5)


def final_days(horizon):
    if horizon < 28:
        return max(1, horizon // 4)
    return min(rules.FINAL_MAX_DAYS, max(rules.FINAL_MIN_DAYS, round(horizon * rules.FINAL_SHARE)))


def calendar(goal, start):
    """Study dates from `start` to the deadline, and where the final stretch begins.

    The final stretch is fixed by the original start date, so replanning
    does not move it.
    """
    deadline = day(goal["deadline"])
    if start >= deadline:
        raise CoachError("The deadline has passed. Set a new goal date.")
    dates = [start + timedelta(n) for n in range((deadline - start).days)]
    dates = [d for d in dates if WEEKDAYS[d.weekday()] in goal["study_days"]
             and d.isoformat() not in goal["days_off"]]
    if not dates:
        raise CoachError("There are no study days before the deadline.")
    return dates, deadline - timedelta(final_days((deadline - day(goal["start"])).days))


def fixed_slots(goal, tasks, start):
    """Career tasks, mocks and weekly reviews, placed before any study.

    Weeks are counted from the original start date, and anything already done
    in a week is not planned again. Returns {date: [(kind, title, minutes,
    extra)]}, where extra is the test kind for a mock and the instructions for
    a career task; then the study dates and the start of the final stretch.
    """
    dates, final = calendar(goal, start)
    first = day(goal["start"])

    def week_of(d):
        return (d - first).days // 7

    finished = [t for t in tasks if t["status"] == "done"]
    done = {(week_of(day(t["date"])), t["kind"]) for t in finished}
    mock_days = {t["done_on"] for t in finished if t["kind"] == "mock"}
    turn = sum(t["kind"] == "mock" for t in finished)
    daily = daily_minutes(goal)
    slots = {d: [] for d in dates}
    weeks = {}
    for d in dates:
        weeks.setdefault(week_of(d), []).append(d)
    every = 1 if (day(goal["deadline"]) - first).days <= 42 else 2

    def add_mock(d):
        nonlocal turn
        kind, title = MOCK_ROTATION[turn % len(MOCK_ROTATION)]
        slots[d].append(("mock", title, min(rules.MOCK_MINUTES, daily), kind))
        turn += 1

    for index, week in weeks.items():
        if daily >= rules.CAREER_MIN_DAILY and (index, "career") not in done:
            title, detail = CAREER_ROTATION[index % len(CAREER_ROTATION)]
            if week[0] >= final:
                title, detail = "Career task: send applications and follow up", "Use the apply skill."
            slots[week[0]].append(("career", title, rules.CAREER_MINUTES, detail))
        learning = [d for d in week if d < final]
        if learning and (index + 1) % every == 0 and (index, "mock") not in done:
            add_mock(learning[-2] if len(learning) > 1 else learning[-1])
        if daily > rules.REVIEW_MINUTES * 2 and (index, "review") not in done:
            slots[week[-1]].append(("review", "Weekly review and replan", rules.REVIEW_MINUTES, None))
    last_mock = max((day(d) for d in mock_days), default=None)
    rest = 0
    for d in (d for d in dates if d >= final):
        if rest == 0 and (last_mock is None or (d - last_mock).days > 1):
            add_mock(d)
            rest = 1
        else:
            rest = 0
    return slots, dates, final


def study_room(daily, taken):
    return max(0, int((daily - taken) * (1 - rules.BUFFER)) // 5 * 5)


def study_minutes(goal, tasks, start):
    """Minutes left for closing gaps before the final stretch."""
    slots, dates, final = fixed_slots(goal, tasks, start)
    daily = daily_minutes(goal)
    return sum(study_room(daily, sum(s[2] for s in slots[d])) for d in dates if d < final)


def gap_minutes(state, skill):
    """Study left on a skill plus the checkpoints along the way."""
    left = minutes_left(state, skill)
    return left + rules.CHECKPOINT_MINUTES * max(1, ceil(left / rules.CHECKPOINT_EVERY))


def ways_out(state, start, gaps, wanted, room):
    """Changes that would each make the plan fit, checked by recalculating."""
    goal, tasks, options = state["goal"], state["tasks"], []
    deadline = day(goal["deadline"])
    for extra in range(1, 157):
        later = dict(goal, deadline=(deadline + timedelta(7 * extra)).isoformat())
        if study_minutes(later, tasks, start) >= wanted:
            options.append(f"Keep {goal['hours_per_week']:g} hours a week and move the "
                           f"deadline to {later['deadline']}.")
            break
    for hours in range(int(goal["hours_per_week"]) + 1, 61):
        if hours / len(goal["study_days"]) > 12:
            break
        if study_minutes(dict(goal, hours_per_week=hours), tasks, start) >= wanted:
            options.append(f"Keep the deadline and study {hours} hours a week.")
            break
    dropped, saved = [], 0
    for skill, minutes in sorted(gaps, key=lambda g: (g[0]["weight"], -g[1])):
        if wanted - saved > room and not skill["critical"]:
            dropped.append(skill["name"])
            saved += minutes
    if dropped and wanted - saved <= room:
        options.append("Keep both and leave out: " + ", ".join(dropped) + ".")
    return options


def feasibility(state, start):
    """Compare the study time available with the time the gaps need."""
    goal = state["goal"]
    final = calendar(goal, start)[1]
    room = study_minutes(goal, state["tasks"], start)
    gaps = [(s, gap_minutes(state, s)) for s in state["skills"] if level(s) < s["required"]]
    wanted = sum(m for _, m in gaps)
    ratio = room / wanted if wanted else None
    verdict = ("nothing to close" if ratio is None else "comfortable" if ratio >= 1.15
               else "tight" if ratio >= 1 else "stretched" if ratio >= 0.7 else "not realistic")
    short = ratio is not None and ratio < 1
    return {"verdict": verdict, "hours_available": round(room / 60, 1),
            "hours_needed": round(wanted / 60, 1), "final_start": final.isoformat(),
            "provisional": bool(untested(state)),
            "options": ways_out(state, start, gaps, wanted, room) if short else []}


def make_task(state, when, kind, title, minutes, skill=None, test=None, detail=""):
    task = {"id": f"T{state['next_task']:03d}", "date": when.isoformat(), "kind": kind,
            "title": title, "minutes": minutes, "skill": skill, "test": test, "detail": detail,
            "status": "todo", "actual": None, "done_on": None, "note": ""}
    state["next_task"] += 1
    state["tasks"].append(task)


def work_kind(done, total):
    share, edge = done / total, 0.0
    for kind, part in rules.WORK_SPLIT:
        edge += part
        if share < edge - 1e-9:
            return kind
    return rules.WORK_SPLIT[-1][0]


def next_skill(queue, last):
    """Pick from the two most valuable unblocked skills, alternating them."""
    holding = {j["skill"]["id"] for j in queue
               if level(j["skill"]) < rules.UNLOCK_LEVEL and j["left"] > j["total"] / 2}
    ready = [j for j in queue if not holding & set(j["skill"]["needs"])]
    top = sorted(ready, key=lambda j: -j["value"])[:2]
    if len(top) == 2 and top[0]["skill"]["id"] == last:
        return top[1]
    return top[0]


def build(state, start, allow_untested=False):
    """Replace every open task from `start` on; finished work is kept."""
    goal = state["goal"]
    if not goal or not state["skills"]:
        raise CoachError("Set a goal and a skill map before planning.")
    missing = untested(state)
    if missing and not allow_untested:
        raise CoachError("Screen these skills first: " + ", ".join(s["name"] for s in missing) + ".")
    verdict = feasibility(state, start)
    slots, dates, final = fixed_slots(goal, state["tasks"], start)
    daily = daily_minutes(goal)

    for task in state["tasks"]:
        if task["status"] == "todo" and task["date"] < start.isoformat():
            task["status"] = "missed"
    state["tasks"] = [t for t in state["tasks"] if t["status"] != "todo"]
    state["next_task"] = max((int(t["id"][1:]) for t in state["tasks"]), default=0) + 1

    queue = []
    for skill in state["skills"]:
        gap = skill["required"] - level(skill)
        if gap > 0:
            left = minutes_left(state, skill)
            boost = rules.CRITICAL_BOOST if skill["critical"] else 1
            queue.append({"skill": skill, "left": left, "total": max(left, minutes_needed(state, skill), 1),
                          "untested": work_done(state, skill) - skill["tested_at"],
                          "value": skill["weight"] * gap * boost})
    recalls, last = [], None
    weakest = sorted(state["skills"], key=lambda s: level(s) / s["required"])

    for index, d in enumerate(dates):
        for kind, title, minutes, extra in slots[d]:
            make_task(state, d, kind, title, minutes, test=extra if kind == "mock" else None,
                      detail=extra if kind == "career" else "")
        taken = sum(s[2] for s in slots[d])
        if d >= final:
            left = daily - taken
            if left >= rules.SHORTEST_SESSION:
                skill = weakest[index % min(3, len(weakest))]
                make_task(state, d, "polish", f"Final revision: {skill['name']}",
                          min(left, rules.SESSION_MINUTES), skill["id"],
                          detail="Redo missed mock questions aloud, then update your CV and stories.")
            continue
        room = study_room(daily, taken)
        due = [r for r in recalls if r[0] <= d][:room // rules.RECALL_MINUTES][:2]
        for item in due:
            recalls.remove(item)
            make_task(state, d, "recall", f"Recall from memory: {item[1]}", rules.RECALL_MINUTES, item[2])
            room -= rules.RECALL_MINUTES
        while queue and room >= rules.SHORTEST_SESSION:
            job = next_skill(queue, last)
            skill = job["skill"]
            last = skill["id"]
            if job["left"] <= 0 or job["untested"] >= rules.CHECKPOINT_EVERY:
                make_task(state, d, "checkpoint", f"Checkpoint test: {skill['name']}",
                          min(room, rules.CHECKPOINT_MINUTES), last, test="checkpoint")
                room -= min(room, rules.CHECKPOINT_MINUTES)
                job["untested"] = 0
                if job["left"] > 0:
                    continue
                queue.remove(job)
                for gap in rules.RECALL_AFTER_DAYS:
                    recalls.append((d + timedelta(gap), skill["name"], last))
                continue
            kind = work_kind(job["total"] - job["left"], job["total"])
            minutes = min(room, rules.SESSION_MINUTES, max(job["left"], rules.SHORTEST_SESSION))
            make_task(state, d, kind, f"{kind.capitalize()}: {skill['name']}", minutes, last,
                      detail=skill[kind])
            job["left"] -= minutes
            job["untested"] += minutes
            room -= minutes
    verdict["left_out"] = [{"skill": j["skill"]["name"], "hours": round(max(0, j["left"]) / 60, 1)}
                           for j in queue]
    state["plan"] = dict(verdict, built=start.isoformat(), pace_used=pace(state))
    state["tasks"].sort(key=lambda t: (t["date"], t["id"]))
    return state["plan"]
