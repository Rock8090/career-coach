import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "career-coach" / "scripts"))

import coach  # noqa: E402
from coachlib import (areas, calendar_file, dashboard, jobs, planner, progress, skills,  # noqa: E402
                      store)
from coachlib.store import CoachError  # noqa: E402

START = date(2027, 1, 4)  # a Monday
SKILLS = [
    {"name": "Basics", "weight": 3, "required": 3, "claimed": 2},
    {"name": "Core", "weight": 5, "required": 4, "critical": True, "claimed": 3, "needs": ["Basics"]},
    {"name": "Extra", "weight": 1, "required": 2},
    {"name": "Interviewing", "weight": 4, "required": 3},
]


def source(when="2026-12-01"):
    return [{"claim": "c", "url": "https://example.com", "date": when}]


def area(name, fit=4, market=3, **changes):
    factors = {f: {"score": market, "evidence": source()} for f in ("demand_now", "outlook", "pay", "entry")}
    factors.update(changes)
    return {"name": name, "fit": dict.fromkeys(("skills", "experience", "education", "interest"), fit),
            "market": factors}


def ladder(skill, marks):
    return [{"skill": skill, "question": "q", "why": "w", "mark": m, "difficulty": d}
            for d, m in marks]


def spoken(skill, value):
    return {"skill": skill, "question": "q", "why": "w",
            "scores": dict.fromkeys(("accuracy", "depth", "evidence", "clarity"), value)}


def ready_state(weeks=16, hours=10, days=("mon", "tue", "wed", "thu", "sat"), level=1):
    state = store.new_state(START)
    planner.set_goal(state, {"role": "Role", "deadline": (START + timedelta(weeks=weeks)).isoformat(),
                             "hours_per_week": hours, "study_days": list(days)}, START)
    skills.set_skills(state, SKILLS)
    marks = [(d, 1 if d <= level else 0) for d in (1, 2, 3)]
    for skill in SKILLS:
        skills.record_test(state, {"kind": "diagnostic", "items": ladder(skill["name"], marks)}, START)
    return state


class Areas(unittest.TestCase):
    def test_ranking_and_score(self):
        state = store.new_state(START)
        areas.set_areas(state, [area("Low", 2, 2), area("High", 5, 5)], START)
        result = areas.ranked(state, START)
        self.assertEqual([r["name"] for r in result], ["High", "Low"])
        self.assertEqual((result[0]["overall"], result[1]["overall"]), (100, 40))

    def test_market_score_needs_a_source(self):
        with self.assertRaisesRegex(CoachError, "no source"):
            areas.clean_area(area("A", outlook={"score": 5}), START)

    def test_future_or_bad_source_is_refused(self):
        for bad in (source("2027-05-01"), [{"claim": "c", "url": "file:///x", "date": "2026-01-01"}]):
            with self.assertRaises(CoachError):
                areas.clean_area(area("A", outlook={"score": 5, "evidence": bad}), START)

    def test_unresearched_area_cannot_win_on_fit_alone(self):
        blank = dict.fromkeys(("demand_now", "outlook", "pay", "entry"), {"score": None})
        state = store.new_state(START)
        areas.set_areas(state, [area("Unknown", 5, **blank), area("Known", 4, 4)], START)
        result = areas.ranked(state, START)
        self.assertEqual(result[0]["name"], "Known")
        self.assertEqual(result[1]["confidence"], "low")


class Marking(unittest.TestCase):
    def test_ladder(self):
        def lv(marks):
            return skills.ladder_level([{"difficulty": d, "mark": m} for d, m in marks])
        self.assertEqual(lv([(1, 1), (2, 1), (3, 0)]), 2)
        self.assertEqual(lv([(3, 1), (4, .5), (5, 0)]), 3.5)
        self.assertEqual(lv([(1, 0), (5, 1)]), 0)  # one lucky hard answer earns nothing
        self.assertEqual(lv([(5, 1)]), 5)

    def test_hours_between_levels(self):
        self.assertEqual(skills.hours_between(0, 2), 23)
        self.assertEqual(skills.hours_between(1.5, 2), 7.5)
        self.assertEqual(skills.hours_between(3, 2), 0)

    def test_diagnostic_replaces_and_mock_nudges(self):
        state = ready_state()
        core = state["skills"][1]
        self.assertEqual(core["current"], 1)
        skills.record_test(state, {"kind": "technical", "items": [spoken("Core", 5)] * 2}, START)
        self.assertEqual(core["current"], 2.6)
        self.assertEqual(state["tests"][-1]["score"], 100)

    def test_too_few_questions(self):
        state = ready_state()
        with self.assertRaisesRegex(CoachError, "at least 3"):
            skills.record_test(state, {"kind": "diagnostic", "items": ladder("Core", [(1, 1)])}, START)

    def test_bad_input_is_refused(self):
        state = ready_state()
        for item in (dict(ladder("Core", [(1, 1)])[0], mark=2), dict(spoken("Nope", 3)),
                     {"skill": "Core", "question": "q", "why": "w"}):
            with self.assertRaises(CoachError):
                skills.record_test(state, {"kind": "quiz", "items": [item]}, START)

    def test_circular_skills(self):
        with self.assertRaisesRegex(CoachError, "circle"):
            skills.set_skills(store.new_state(START), [
                {"name": "A", "weight": 1, "required": 1, "needs": ["B"]},
                {"name": "B", "weight": 1, "required": 1, "needs": ["A"]}])

    def test_editing_the_map_keeps_tested_levels(self):
        state = ready_state()
        skills.set_skills(state, SKILLS)
        self.assertFalse(skills.untested(state))


class Planning(unittest.TestCase):
    def test_plan_rules_hold_for_many_schedules(self):
        for weeks in (1, 2, 5, 12, 26, 52):
            for hours, days in ((2, ("sun",)), (5, ("mon", "wed")), (12, ("mon", "tue", "fri", "sat")),
                                (40, ("mon", "tue", "wed", "thu", "fri"))):
                with self.subTest(weeks=weeks, hours=hours):
                    state = ready_state(weeks, hours, days)
                    planner.build(state, START)
                    limit = planner.daily_minutes(state["goal"])
                    per_day = {}
                    for t in state["tasks"]:
                        per_day[t["date"]] = per_day.get(t["date"], 0) + t["minutes"]
                        self.assertLess(t["date"], state["goal"]["deadline"])
                        self.assertIn(planner.WEEKDAYS[store.day(t["date"]).weekday()], days)
                        self.assertGreater(t["minutes"], 0)
                    self.assertTrue(per_day)
                    self.assertLessEqual(max(per_day.values()), limit)
                    self.assertEqual(len({t["id"] for t in state["tasks"]}), len(state["tasks"]))
                    self.assertTrue(any(t["kind"] == "mock" for t in state["tasks"]))

    def test_needed_skill_is_half_done_before_the_next_starts(self):
        state = ready_state(40, 15)
        needed = skills.minutes_left(state, state["skills"][0])
        planner.build(state, START)
        first_core = next(t["date"] for t in state["tasks"] if t["skill"] == "core" and t["kind"] == "learn")
        before = sum(t["minutes"] for t in state["tasks"] if t["skill"] == "basics"
                     and t["kind"] in skills.WORK_KINDS and t["date"] <= first_core)
        self.assertGreaterEqual(before, needed / 2)

    def test_long_climbs_are_tested_along_the_way(self):
        state = ready_state(52, 15)
        planner.build(state, START)
        minutes = 0
        for t in (t for t in state["tasks"] if t["skill"] == "core"):
            minutes = 0 if t["kind"] == "checkpoint" else minutes + t["minutes"] * (t["kind"] in skills.WORK_KINDS)
            self.assertLessEqual(minutes, 660)

    def test_weekly_replanning_does_not_postpone_mocks_or_checkpoints(self):
        state = ready_state(16)
        for week in range(8):
            today = START + timedelta(7 * week)
            planner.build(state, today)
            for t in progress.tasks_on(state, today, today + timedelta(6)):
                t.update(status="done", done_on=t["date"], actual=t["minutes"])
        finished = [t["kind"] for t in state["tasks"] if t["status"] == "done"]
        self.assertEqual(finished.count("mock"), 4)
        self.assertGreater(finished.count("checkpoint"), 0)
        self.assertGreater(finished.count("practise"), 0)

    def test_replanning_twice_changes_nothing(self):
        state = ready_state(16)
        planner.build(state, START)
        def outline():
            return [(t["date"], t["title"], t["minutes"]) for t in state["tasks"]]
        first = outline()
        planner.build(state, START)
        self.assertEqual(outline(), first)

    def test_no_new_topics_in_the_final_stretch(self):
        state = ready_state(12)
        plan = planner.build(state, START)
        late = [t["kind"] for t in state["tasks"] if t["date"] >= plan["final_start"]]
        self.assertFalse({"learn", "practise", "build", "checkpoint"} & set(late))

    def test_short_deadline_offers_ways_out_that_work(self):
        state = ready_state(8)
        result = planner.feasibility(state, START)
        self.assertEqual(result["verdict"], "not realistic")
        self.assertTrue(result["options"])
        later = result["options"][0].split("deadline to ")[1].rstrip(".")
        state["goal"]["deadline"] = later
        self.assertIn(planner.feasibility(state, START)["verdict"], ("comfortable", "tight"))

    def test_plan_refuses_untested_skills(self):
        state = ready_state()
        state["skills"][0]["current"] = None
        with self.assertRaisesRegex(CoachError, "Screen"):
            planner.build(state, START)

    def test_replan_keeps_finished_work_and_credits_it(self):
        state = ready_state(20)
        planner.build(state, START)
        first = next(t for t in state["tasks"] if t["kind"] == "learn")
        skill = next(s for s in state["skills"] if s["id"] == first["skill"])
        before = skills.minutes_left(state, skill)
        progress.close_task(state, first["id"], "done", START, first["minutes"])
        self.assertEqual(skills.minutes_left(state, skill), before - first["minutes"])
        later = START + timedelta(7)
        planner.build(state, later)
        self.assertEqual(progress.find_task(state, first["id"])["status"], "done")
        self.assertTrue(any(t["status"] == "missed" for t in state["tasks"]))
        self.assertTrue(all(t["date"] >= later.isoformat() for t in state["tasks"] if t["status"] == "todo"))

    def test_credit_after_a_checkpoint(self):
        """Hours that raised the level are used up; hours that did not count for half at most."""
        for marks, level in (([(1, 1), (2, 1), (3, 1)], 2.4), ([(1, 1), (2, 0)], 1)):
            with self.subTest(level=level):
                state = ready_state(20)
                planner.build(state, START)
                core = state["skills"][1]
                for t in state["tasks"]:
                    if t["skill"] == "core" and t["kind"] in skills.WORK_KINDS:
                        t.update(status="done", done_on=t["date"], actual=t["minutes"])
                skills.record_test(state, {"kind": "checkpoint", "items": ladder("Core", marks)}, START)
                self.assertEqual(core["current"], level)
                needed = skills.minutes_needed(state, core)
                self.assertGreaterEqual(skills.minutes_left(state, core), round(needed / 2))

class Progress(unittest.TestCase):
    def test_untested_counts_as_zero(self):
        state = store.new_state(START)
        skills.set_skills(state, SKILLS)
        self.assertEqual(progress.readiness(state)["score"], 0)

    def test_ready_needs_skills_and_mocks(self):
        state = ready_state()
        for s in state["skills"]:
            s["current"] = 5
        self.assertNotEqual(progress.readiness(state)["band"], "ready")
        for _ in range(2):
            skills.record_test(state, {"kind": "mixed", "items": [spoken("Core", 4)] * 3}, START)
        result = progress.readiness(state)
        self.assertEqual((result["band"], result["score"]), ("ready", 84))

    def test_a_test_task_needs_a_result(self):
        state = ready_state(20)
        planner.build(state, START)
        mock = next(t for t in state["tasks"] if t["kind"] == "mock")
        with self.assertRaisesRegex(CoachError, "Record its result"):
            progress.close_task(state, mock["id"], "done", store.day(mock["date"]))
        skills.record_test(state, {"kind": "quiz", "items": [spoken("Core", 3)]}, store.day(mock["date"]))
        progress.close_task(state, mock["id"], "done", store.day(mock["date"]))

    def test_review_notices_a_missed_week(self):
        state = ready_state(20)
        planner.build(state, START)
        result = progress.review(state, START + timedelta(7))
        self.assertEqual(result["done_minutes"], 0)
        self.assertIn("Less than half", result["advice"])

    def test_next_step_order(self):
        state = store.new_state(START)
        self.assertEqual(progress.next_step(state, START)[0], "discover")
        state = ready_state()
        state["profile"] = {"x": 1}
        self.assertEqual(progress.next_step(state, START)[0], "plan")
        planner.build(state, START)
        self.assertEqual(progress.next_step(state, START)[0], "today")
        self.assertEqual(progress.next_step(state, store.day(state["goal"]["deadline"]))[0], "review")


class Jobs(unittest.TestCase):
    def test_job_updates_and_funnel(self):
        state = store.new_state(START)
        for stage in ("applied", "interview", "rejected"):
            jobs.upsert_job(state, {"company": "X", "role": "Y", "stage": stage}, START)
        self.assertEqual(len(state["jobs"]), 1)
        self.assertEqual(jobs.funnel(state), {"applied": 1, "screen": 1, "interview": 1, "offer": 0})

    def test_offers(self):
        def offer(name, pay, growth):
            return {"name": name, "scores": {"pay": pay, "growth": growth}}
        result = jobs.compare_offers({"weights": {"pay": 75, "growth": 25},
                                      "offers": [offer("A", 1, 5), offer("B", 5, 1)]})
        self.assertEqual([(o["name"], o["total"]) for o in result["offers"]], [("B", 80), ("A", 40)])


class Output(unittest.TestCase):
    def test_dashboard_escapes_text(self):
        state = ready_state()
        state["goal"]["role"] = "<script>alert(1)</script>"
        planner.build(state, START)
        progress.log_readiness(state, START)
        page = dashboard.build(state, START)
        self.assertNotIn("<script>", page)

    def test_calendar_lines(self):
        state = ready_state()
        planner.build(state, START)
        text = calendar_file.build(state)
        self.assertTrue(all(len(line.encode()) <= 75 for line in text.split("\r\n")))
        self.assertEqual(text.count("BEGIN:VEVENT"), len({t["date"] for t in state["tasks"]}))


class CommandLine(unittest.TestCase):
    def call(self, folder, *args):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = coach.main(["--dir", str(folder), "--today", START.isoformat(), *args])
        return code, out.getvalue(), err.getvalue()

    def test_files_and_errors(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, _, err = self.call(tmp, "status")
            self.assertEqual(code, 1)
            self.assertIn("init", err)
            self.assertEqual(self.call(tmp, "init")[0], 0)
            self.assertEqual(self.call(tmp, "init")[0], 1)
            bad = Path(tmp) / "bad.json"
            bad.write_text("{")
            before = store.state_path(tmp).read_text()
            self.assertEqual(self.call(tmp, "skills", str(bad))[0], 1)
            self.assertEqual(store.state_path(tmp).read_text(), before)
            self.assertEqual(json.loads(self.call(tmp, "--json", "status")[1])["next"], "discover")
            self.assertEqual(self.call(tmp, "dashboard")[0], 0)


if __name__ == "__main__":
    unittest.main()
