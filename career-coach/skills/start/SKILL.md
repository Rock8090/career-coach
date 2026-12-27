---
name: start
description: Use when the user wants career coaching, asks what to do next, returns to an earlier plan, or does not know which career-coach skill fits. Reads the saved progress and leads them to the right step.
---

# Start or continue

Before you start, read `${CLAUDE_PLUGIN_ROOT}/references/coaching-rules.md`. For commands and JSON formats, read `${CLAUDE_PLUGIN_ROOT}/references/engine.md`. `coach` below means `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/coach.py"`.

1. Run `coach status`.
2. If there is no coaching file, say in two sentences what will happen: pick a career area, set a deadline, take a screening test, then work through daily tasks and mocks until ready. Tell them the data stays in the `career-coach-data` folder. Run `coach init`, then follow the `discover` skill.
3. If there is a file, give the goal, days left, readiness score and the one next step from `status`. Then follow the skill it names.

The order is `discover`, `roadmap`, `screen`, `plan`, then `today` and `mock` repeatedly, with `review` each week. `apply`, `stories` and `offer` can be used at any point.

If the user asks for something specific, do that instead of insisting on the order. If they arrive with an interview in the next few days, skip the long route: set the interview date as the deadline, list only the five or six skills that interview will test, then screen and mock.
