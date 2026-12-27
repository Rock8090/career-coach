"""Skill map, study-hour estimates and test marking."""

from . import rules
from .store import CoachError, day, need, number, slug

WORK_KINDS = [kind for kind, _ in rules.WORK_SPLIT]
TEST_KINDS = ("diagnostic", "checkpoint", "quiz", "technical", "behavioural", "mixed")


def set_skills(state, raw_skills):
    if not isinstance(raw_skills, list) or not raw_skills:
        raise CoachError("Give a JSON list of skills.")
    old = {s["id"]: s for s in state["skills"]}
    skills = []
    for raw in raw_skills:
        need(raw, "name", "weight", "required", where="skill")
        name = raw["name"]
        sid = slug(raw.get("id") or name)
        before = old.get(sid, {})
        skills.append({
            "id": sid, "name": name,
            "weight": number(raw["weight"], 1, 5, f"{name}: weight"),
            "required": number(raw["required"], 1, rules.MAX_LEVEL, f"{name}: required"),
            "critical": bool(raw.get("critical", False)),
            "claimed": number(raw.get("claimed", 0), 0, rules.MAX_LEVEL, f"{name}: claimed"),
            "effort": number(raw.get("effort", 1), 0.25, 3, f"{name}: effort"),
            "needs": [slug(n) for n in raw.get("needs", [])],
            "learn": raw.get("learn", ""), "practise": raw.get("practise", ""),
            "build": raw.get("build", ""), "source": raw.get("source", ""),
            "current": before.get("current"), "history": before.get("history", []),
            "credited": before.get("credited", 0), "tested_at": before.get("tested_at", 0),
        })
    ids = [s["id"] for s in skills]
    if len(set(ids)) != len(ids):
        raise CoachError("Two skills have the same name.")
    for skill in skills:
        unknown = set(skill["needs"]) - set(ids)
        if unknown:
            raise CoachError(f"{skill['name']} needs unknown skills: {', '.join(sorted(unknown))}.")
    check_cycles({s["id"]: s["needs"] for s in skills})
    state["skills"] = skills


def check_cycles(needs):
    finished, visiting = set(), set()

    def visit(node):
        if node in finished:
            return
        if node in visiting:
            raise CoachError(f"Skills depend on each other in a circle, through {node}.")
        visiting.add(node)
        for other in needs[node]:
            visit(other)
        visiting.remove(node)
        finished.add(node)

    for node in needs:
        visit(node)


def level(skill):
    """Measured level, or the claimed one until a test has been taken."""
    return skill["current"] if skill["current"] is not None else skill["claimed"]


def untested(state):
    return [s for s in state["skills"] if s["current"] is None]


def hours_between(low, high, effort=1.0):
    """Hours to climb from one level to another, allowing part levels."""
    total = 0.0
    for step, hours in enumerate(rules.HOURS_PER_LEVEL):
        total += hours * max(0.0, min(high, step + 1) - max(low, step))
    return total * effort


def pace(state):
    """Actual time divided by planned time, once five tasks have been timed."""
    timed = [t for t in state["tasks"] if t["status"] == "done" and t.get("actual")]
    if len(timed) < 5:
        return 1.0
    ratio = sum(t["actual"] for t in timed) / sum(t["minutes"] for t in timed)
    return round(min(1.8, max(0.6, ratio)), 2)


def work_done(state, skill):
    """All study minutes finished on a skill so far."""
    return sum(t.get("actual") or t["minutes"] for t in state["tasks"]
               if t["skill"] == skill["id"] and t["status"] == "done" and t["kind"] in WORK_KINDS)


def minutes_needed(state, skill):
    return hours_between(level(skill), skill["required"], skill["effort"]) * 60 * pace(state)


def minutes_left(state, skill):
    """Study minutes still needed, crediting work the level does not show yet."""
    credit = work_done(state, skill) - skill["credited"]
    return max(0, round(minutes_needed(state, skill) - credit))


def settle_credit(state, skill, kind, before):
    """After a test, work off the credit that the new level already reflects."""
    done = work_done(state, skill)
    if kind in ("diagnostic", "checkpoint"):
        skill["tested_at"] = done
    if kind == "diagnostic":
        skill["credited"] = done
        return
    gained = hours_between(before or 0, skill["current"], skill["effort"]) * 60 * pace(state)
    credit = max(0, done - skill["credited"] - gained)
    if kind == "checkpoint":
        credit = min(credit, rules.CREDIT_CAP * minutes_needed(state, skill))
    skill["credited"] = done - credit


def ladder_level(items):
    """Estimate a 0 to 5 level from questions of rising difficulty.

    Climbs one level at a time, adding the average mark at that difficulty, and
    stops at the first level marked below half. A level with no questions takes
    the mark of the next harder one that was asked.
    """
    marks = {}
    for item in items:
        marks.setdefault(item["difficulty"], []).append(item["mark"])
    average = {d: sum(m) / len(m) for d, m in marks.items()}
    total = 0.0
    for step in range(1, rules.MAX_LEVEL + 1):
        harder = [d for d in sorted(average) if d >= step]
        if not harder:
            break
        mark = average[harder[0]]
        total += mark
        if mark < 0.5:
            break
    return round(total, 1)


def clean_item(raw, known, index):
    where = f"item {index}"
    need(raw, "skill", "question", "why", where=where)
    sid = slug(raw["skill"])
    if sid not in known:
        raise CoachError(f"{where}: {raw['skill']!r} is not in the skill map.")
    item = {"skill": sid, "question": raw["question"], "answer": raw.get("answer", ""),
            "why": raw["why"]}
    if "scores" in raw:
        item["scores"] = {part: number(raw["scores"].get(part), 0, 5, f"{where}: {part}")
                          for part in rules.ANSWER_WEIGHTS}
        item["percent"] = round(sum(item["scores"][p] * w for p, w in rules.ANSWER_WEIGHTS.items()) / 5)
    elif "mark" in raw:
        item["mark"] = number(raw["mark"], 0, 1, f"{where}: mark")
        item["difficulty"] = number(raw.get("difficulty"), 1, 5, f"{where}: difficulty")
        if item["difficulty"] != int(item["difficulty"]):
            raise CoachError(f"{where}: difficulty must be a whole number.")
    else:
        raise CoachError(f"{where} needs either scores (interview) or mark and difficulty (test).")
    return item


def observed_level(items):
    ladder = [i for i in items if "mark" in i]
    spoken = [i for i in items if "scores" in i]
    parts = []
    if ladder:
        parts.append((ladder_level(ladder), len(ladder)))
    if spoken:
        # Clarity and evidence are interview skills; knowledge is the other two.
        mean = sum((i["scores"]["accuracy"] + i["scores"]["depth"]) / 2 for i in spoken) / len(spoken)
        parts.append((mean, len(spoken)))
    return sum(lv * n for lv, n in parts) / sum(n for _, n in parts)


def test_score(items):
    """Overall percentage. Harder test questions count for more."""
    top = bottom = 0.0
    for item in items:
        weight = item.get("difficulty", 3)
        value = item["mark"] * 100 if "mark" in item else item["percent"]
        top += weight * value
        bottom += weight
    return round(top / bottom)


def record_test(state, raw, today):
    need(raw, "kind", "items", where="test")
    kind = raw["kind"]
    if kind not in TEST_KINDS:
        raise CoachError(f"Test kind must be one of: {', '.join(TEST_KINDS)}.")
    when = day(raw["date"], "test date") if raw.get("date") else today
    if when > today:
        raise CoachError("A test cannot be dated in the future.")
    if state["tests"] and when.isoformat() < state["tests"][-1]["date"]:
        raise CoachError("Tests must be recorded in date order.")
    by_id = {s["id"]: s for s in state["skills"]}
    items = [clean_item(item, by_id, n) for n, item in enumerate(raw["items"], 1)]
    groups = {}
    for item in items:
        groups.setdefault(item["skill"], []).append(item)
    for sid, group in groups.items():
        least = rules.MIN_ITEMS.get(kind, 1)
        if len(group) < least:
            raise CoachError(f"A {kind} needs at least {least} questions on {by_id[sid]['name']}.")
        if kind == "diagnostic" and any("mark" not in i for i in group):
            raise CoachError("A diagnostic uses mark and difficulty for every question.")
    changes = []
    for sid, group in groups.items():
        skill, seen = by_id[sid], observed_level(group)
        pull = rules.TEST_PULL.get(kind) or rules.TEST_PULL["mock" if len(group) > 1 else "mock_single"]
        before = skill["current"]
        after = seen if before is None else before + pull * (seen - before)
        skill["current"] = round(after, 1)
        settle_credit(state, skill, kind, before)
        skill["history"].append({"date": when.isoformat(), "level": skill["current"], "source": kind})
        changes.append({"skill": skill["name"], "before": before, "after": skill["current"],
                        "required": skill["required"], "questions": len(group)})
    test = {"id": f"M{len(state['tests']) + 1:03d}", "date": when.isoformat(), "kind": kind,
            "title": raw.get("title") or kind.capitalize(), "score": test_score(items),
            "items": items, "next_focus": raw.get("next_focus", ""), "changes": changes}
    state["tests"].append(test)
    return test
