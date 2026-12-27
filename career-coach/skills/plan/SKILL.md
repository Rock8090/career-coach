---
name: plan
description: Use when the user wants daily or weekly tasks, a study schedule, a timetable to the deadline, or to rebuild a plan after falling behind. Turns measured gaps into dated tasks.
---

# Build the plan

Before you start, read `${CLAUDE_PLUGIN_ROOT}/references/coaching-rules.md`. For commands and JSON formats, read `${CLAUDE_PLUGIN_ROOT}/references/engine.md`. `coach` below means `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/coach.py"`.

1. Run `coach status`. If skills are untested, follow the `screen` skill first. If the user refuses, use `coach plan --allow-untested` and tell them the plan rests on claimed levels.
2. Run `coach plan`. It places mocks, checkpoints, recall sessions, weekly reviews and career tasks, then fills the rest with the most valuable gaps. It keeps finished work.
3. If anything did not fit, say what, and give the engine's options. Let the user choose, change the goal or skill map, and run it again.
4. Show the weekly table and the first week's tasks from `coach week`. Explain in two sentences why it starts where it starts.
5. Offer `coach calendar` for their calendar app and `coach dashboard` for a progress page.

Never write task dates by hand. If the user wants a different schedule, change hours, study days, days off, weights or `needs`, and rebuild.

A skill's level only changes when it is tested. Finishing tasks brings the checkpoint closer; it does not raise the score.
