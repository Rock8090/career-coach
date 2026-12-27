#!/usr/bin/env python3
"""Play eight weeks of coaching for Asha, an invented person, with fixed dates.

Everything here is made up, including the market scores. It shows what the
engine does with answers and marks; run it to see each step's real output.

    python3 examples/demo.py [folder]
"""

import io
import json
import sys
import tempfile
from contextlib import redirect_stdout
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "career-coach" / "scripts"))
import coach  # noqa: E402

START = date(2027, 1, 4)


def fake(score):
    return {"score": score, "evidence": [
        {"claim": "Invented for this example", "url": "https://example.com", "date": "2026-12-01"}]}


def area(name, fit, market):
    return {"name": name, "fit": dict(zip(("skills", "experience", "education", "interest"), fit)),
            "market": {f: fake(s) if s is not None else {"score": None}
                       for f, s in zip(("demand_now", "outlook", "pay", "entry"), market)}}


PROFILE = {"education": ["BSc Statistics"], "experience": ["3 years as a reporting analyst"],
           "skills": [{"name": "SQL", "evidence": "Weekly sales reports"}]}
AREAS = [area("Analytics engineering", (4, 4, 4, 5), (4, 4, 4, 3)),
         area("Data science", (3, 2, 4, 4), (4, 4, 4, 2)),
         area("Product analytics", (4, 3, 4, 3), (3, 3, None, 3))]
GOAL = {"role": "Analytics engineer", "area": "Analytics engineering", "deadline": "2027-06-28",
        "hours_per_week": 10, "study_days": ["mon", "tue", "wed", "thu", "sat"]}
SKILLS = [
    {"name": "SQL", "weight": 5, "required": 4, "critical": True, "claimed": 4,
     "learn": "Window functions and query plans", "practise": "Three timed problems", "build": "Rewrite one slow report"},
    {"name": "Data modelling", "weight": 5, "required": 3, "critical": True, "claimed": 2, "needs": ["SQL"],
     "learn": "Facts, dimensions and grain", "practise": "Model a shop from its receipts", "build": "Publish a small warehouse"},
    {"name": "Python", "weight": 3, "required": 3, "claimed": 2,
     "learn": "Functions, files and tests", "practise": "Clean a messy file", "build": "A tested loading script"},
    {"name": "Testing and version control", "weight": 3, "required": 3, "claimed": 1,
     "learn": "Branches, reviews and data tests", "practise": "Fix a failing check", "build": "Add checks to your project"},
    {"name": "Explaining work", "weight": 4, "required": 3, "claimed": 3,
     "learn": "Answer first, then support", "practise": "Two-minute explanations", "build": "Record one project talk"},
]
MEASURED = {"SQL": 3, "Data modelling": 1, "Python": 2, "Testing and version control": 1, "Explaining work": 2}


def ladder(skill, level):
    return [{"skill": skill, "question": f"Level {d} question", "why": "Example mark",
             "mark": 1 if d <= level else 0, "difficulty": d} for d in range(1, 5)]


def answers(skill, value):
    return [{"skill": skill, "question": "Interview question", "why": "Example mark",
             "scores": dict.fromkeys(("accuracy", "depth", "evidence", "clarity"), value)}] * 2


def main():
    folder = Path(sys.argv[1] if len(sys.argv) > 1 else tempfile.mkdtemp()) / "career-coach-data"

    def run(today, *args, data=None, show=True):
        sys.stdin = io.StringIO(json.dumps(data))
        out = io.StringIO()
        with redirect_stdout(out):
            code = coach.main(["--dir", str(folder), "--today", today.isoformat(),
                               *args, *(["-"] if data is not None else [])])
        if code:
            sys.exit(f"{args} failed")
        if show:
            print(f"\n$ coach {' '.join(args)}   [{today}]\n\n{out.getvalue().strip()}")
        return out.getvalue()

    run(START, "init", show=False)
    run(START, "profile", data=PROFILE, show=False)
    run(START, "areas", data=AREAS)
    run(START, "goal", data=GOAL)
    run(START, "skills", data=SKILLS, show=False)
    run(START, "feasibility")
    run(START, "test", data={"kind": "diagnostic", "title": "Screening",
                             "items": [q for s, v in MEASURED.items() for q in ladder(s, v)]})
    run(START, "plan")
    run(START, "today")

    level, sat = 2, {}
    for offset in range(56):
        today = START + timedelta(offset)
        for task in json.loads(run(today, "--json", "today", show=False))["tasks"]:
            if offset % 11 == 10:
                continue  # Asha misses a day now and then
            if task["kind"] == "mock":
                level += 0.5
                run(today, "test", show=False, data={
                    "kind": task["test"], "title": task["title"], "next_focus": "Give the result, with a number",
                    "items": answers("SQL", level) + answers("Explaining work", level)})
            elif task["kind"] == "checkpoint":
                name = task["title"].split(": ")[1]
                sat[name] = sat.get(name, 0) + 1
                reached = MEASURED[name] + (1 if sat[name] > 1 else 0)  # improves at the second try
                run(today, "test", show=False, data={"kind": "checkpoint", "title": task["title"],
                                                     "items": ladder(name, reached)})
            run(today, "done", task["id"], "--minutes", str(round(task["minutes"] * 1.1)), show=False)
        if today.weekday() == 5:
            run(today, "plan", "--start", (today + timedelta(1)).isoformat(), show=False)
    end = START + timedelta(56)
    run(end, "asset", "cv", "1", show=False)
    run(end, "review")
    run(end, "dashboard")
    run(end, "calendar")


if __name__ == "__main__":
    main()
