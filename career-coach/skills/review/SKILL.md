---
name: review
description: Use when the user wants a weekly review, progress report or readiness score, has fallen behind, or wants to know if they will be ready before the deadline.
---

# Weekly review

Before you start, read `${CLAUDE_PLUGIN_ROOT}/references/coaching-rules.md`. For commands and JSON formats, read `${CLAUDE_PLUGIN_ROOT}/references/engine.md`. `coach` below means `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/coach.py"`.

1. Run `coach review`.
2. Give the facts first: tasks and time done against planned, tests taken, readiness and how it moved, and the forecast.
3. Ask what got in the way. Separate three causes, because each has a different fix:
   - **no time**: lower the weekly hours to what is real
   - **too hard**: add the missing earlier skill to `needs`, or raise `effort`
   - **avoiding it**: make the next task 15 minutes long and do it together now
4. If the forecast is late or tasks are overdue, change what needs changing and run `coach plan`. Show what moved.
5. Every fourth week, check the goal itself. Look for new adverts and market changes. If the target has shifted, update the skill map. If they no longer want it, go back to `discover`; that is a good use of the review.
6. Run `coach dashboard`.

## Final stretch

From the date the plan calls the final stretch, stop new topics. Work from the blockers in `coach readiness`. Two days before a real interview, move to light revision, logistics and rest.

If they are not ready by the deadline, say so clearly and give the choices: apply anyway for the practice, aim for a nearer role, or move the date.
