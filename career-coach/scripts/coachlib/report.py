"""Plain Markdown output for each command."""

from datetime import timedelta

from .store import day


def rows(headers, body):
    lines = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    lines += ["| " + " | ".join(str(c).replace("|", "/") for c in row) + " |" for row in body]
    return "\n".join(lines)


def areas(scores):
    text = rows(["Rank", "Area", "Overall", "Fit", "Market", "Confidence"],
                [(n, s["name"], s["overall"], s["fit"], "not researched" if s["market"] is None else s["market"],
                  s["confidence"]) for n, s in enumerate(scores, 1)])
    notes = []
    for s in scores:
        if s["not_researched"]:
            notes.append(f"- {s['name']}: not researched: {', '.join(s['not_researched'])}.")
        if s["stale_sources"]:
            notes.append(f"- {s['name']}: sources over a year old: {'; '.join(s['stale_sources'])}.")
    if len(scores) > 1 and scores[0]["overall"] - scores[1]["overall"] < 5:
        notes.append(f"- {scores[0]['name']} and {scores[1]['name']} are too close to separate by score.")
    return text + ("\n\n" + "\n".join(notes) if notes else "")


def fit(result):
    lines = [f"**Verdict: {result['verdict']}.** {result['hours_needed']:g} study hours needed, "
             f"{result['hours_available']:g} available before the final stretch starts on {result['final_start']}."]
    if result["provisional"]:
        lines.append("Provisional: some levels are claimed, not tested.")
    lines += [f"- {o}" for o in result["options"]]
    if result.get("left_out"):
        lines.append("Did not fit: " + ", ".join(f"{x['skill']} ({x['hours']:g} h)" if x["hours"] else f"{x['skill']} (last checkpoint)" for x in result["left_out"]) + ".")
    return "\n".join(lines)


def test(result):
    changes = rows(["Skill", "Before", "Now", "Needed", "Questions"],
                   [(c["skill"], "untested" if c["before"] is None else f"{c['before']:g}", f"{c['after']:g}",
                     f"{c['required']:g}", c["questions"]) for c in result["changes"]])
    return f"**{result['title']}: {result['score']}%** ({result['id']})\n\n{changes}"


def readiness(result):
    parts = result["parts"]
    lines = [f"**Readiness {result['score']}/100: {result['band']}.** Skills {parts['skills']}, "
             f"mocks {parts['mocks']}, application materials {parts['assets']}."]
    if result["blockers"]:
        lines += ["", "Before you are ready:"] + [f"- {b}" for b in result["blockers"]]
    return "\n".join(lines)


def task_line(task):
    mark = {"done": "x", "todo": " "}.get(task["status"], "-")
    detail = f": {task['detail']}" if task["detail"] else ""
    return f"- [{mark}] {task['id']} **{task['title']}** ({task['minutes']} min){detail}"


def tasks(found, late, today, due_jobs=()):
    lines = [f"## {today:%A %d %B %Y}", ""]
    lines += [task_line(t) for t in found] or ["Nothing planned. This is a day off."]
    open_minutes = sum(t["minutes"] for t in found if t["status"] == "todo")
    if open_minutes:
        lines += ["", f"{open_minutes} minutes left today."]
    if late:
        lines += ["", f"Overdue: {len(late)}. Oldest first:"] + [task_line(t) for t in late[:3]]
    if due_jobs:
        lines += ["", "Applications to act on:"]
        lines += [f"- {j['company']}, {j['role']}: {j.get('next_action') or 'follow up'}" for j in due_jobs]
    return "\n".join(lines)


def week(found, start):
    lines = []
    for n in range(7):
        when = start + timedelta(n)
        today = [t for t in found if t["date"] == when.isoformat()]
        if today:
            lines += [f"### {when:%a %d %b}, {sum(t['minutes'] for t in today)} min"]
            lines += [task_line(t) for t in today] + [""]
    return "\n".join(lines) or "Nothing planned this week."


def roadmap(state):
    """Month-free outline: which skills each week works on, and its milestones."""
    if not state["tasks"]:
        return ""
    start, weeks = day(state["plan"]["built"]), {}
    for t in state["tasks"]:
        if day(t["date"]) >= start:
            weeks.setdefault((day(t["date"]) - start).days // 7, []).append(t)
    names = {s["id"]: s["name"] for s in state["skills"]}
    body = []
    for n, found in weeks.items():
        focus = dict.fromkeys(names[t["skill"]] for t in found
                              if t["kind"] in ("learn", "practise", "build") and t["skill"] in names)
        marks = [t["title"] for t in found if t["kind"] in ("checkpoint", "mock")]
        body.append((n + 1, f"{start + timedelta(7 * n):%d %b}", ", ".join(focus) or "Final revision",
                     "; ".join(marks) or "None", round(sum(t["minutes"] for t in found) / 60, 1)))
    return rows(["Week", "From", "Focus", "Tests", "Hours"], body)


def review(result):
    lines = [f"**Last 7 days:** {result['tasks_done']} of {result['tasks_planned']} tasks, "
             f"{result['done_minutes']} of {result['planned_minutes']} minutes. {result['overdue']} overdue.",
             f"**Left:** {result['study_hours_left']:g} study hours and {result['days_left']} days."]
    if result["pace"] != 1:
        lines.append(f"**Pace:** tasks take {result['pace']:g} times the planned time.")
    if result["forecast_finish"]:
        lines.append(f"**Forecast:** at this speed the study finishes about {result['forecast_finish']}.")
    lines += [f"- {t['title']}: {t['score']}%" for t in result["tests_this_week"]]
    lines += ["", readiness(result["readiness"]), "", f"**Do next:** {result['advice']}"]
    if result.get("feasibility"):
        lines += ["", fit(result["feasibility"])]
    return "\n".join(lines)


def offers(result):
    factors = list(result["weights"])
    text = rows(["Offer", "Total"] + [f"{f} ({result['weights'][f]:g})" for f in factors],
                [[o["name"], o["total"]] + [f"{o['scores'][f]:g}" for f in factors] for o in result["offers"]])
    return text + ("\n\nThe top two are too close for the score to decide." if result["too_close_to_call"] else "")
