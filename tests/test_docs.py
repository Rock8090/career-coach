"""The instructions Claude reads must match what the engine accepts."""

import json
import re
import sys
import unittest
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLUGIN = ROOT / "career-coach"
sys.path.insert(0, str(PLUGIN / "scripts"))

import coach  # noqa: E402
from coachlib import areas, jobs, planner, skills, store  # noqa: E402

TODAY = date(2027, 1, 4)
GUIDE = (PLUGIN / "references" / "engine.md").read_text(encoding="utf-8")
SKILLS = sorted((PLUGIN / "skills").glob("*/SKILL.md"))


def example(name):
    """The first JSON block after the paragraph that starts with **name**."""
    return json.loads(re.search(rf"\*\*{name}\*\*.*?```json\n(.*?)```", GUIDE, re.S).group(1))


class Docs(unittest.TestCase):
    def test_every_format_example_is_accepted(self):
        state = store.new_state(TODAY)
        areas.clean_area(example("areas")[0], TODAY)
        state["areas"] = [{"id": "name-from-areas-optional"}]
        planner.set_goal(state, example("goal"), TODAY)
        skill = example("skills")[0]
        skills.set_skills(state, [dict(skill, name="First"), dict(skill, name="Another skill", needs=[])])
        test = example("test")
        for item in test["items"]:
            item["skill"] = "First"
        skills.record_test(state, test, TODAY)
        jobs.upsert_job(state, example("job"), TODAY)
        jobs.upsert_story(state, example("story"))
        jobs.compare_offers(example("offers"))
        store.need(example("profile"), "education", "experience", "skills")

    def test_every_command_is_documented_and_real(self):
        real = next(a for a in coach.parser()._actions if a.dest == "command").choices
        table = GUIDE.split("| Command |")[1].split("\n\n")[0]
        for name in real:
            self.assertRegex(table, rf"`{name}\b")
        for path in SKILLS:
            for used in re.findall(r"`coach (\w+)", path.read_text(encoding="utf-8")):
                self.assertIn(used, real, path.parent.name)

    def test_skill_files(self):
        names = {p.parent.name for p in SKILLS}
        for path in SKILLS:
            text = path.read_text(encoding="utf-8")
            self.assertIn(f"\nname: {path.parent.name}\n", text)
            for ref in re.findall(r"\$\{CLAUDE_PLUGIN_ROOT\}/([\w./-]+)", text):
                self.assertTrue((PLUGIN / ref).exists(), f"{path.parent.name}: {ref}")
            for other in re.findall(r"`(\w+)` skill", text):
                self.assertIn(other, names, path.parent.name)


if __name__ == "__main__":
    unittest.main()
