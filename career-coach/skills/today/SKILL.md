---
name: today
description: Use when the user asks what to study or do today or this week, wants to start a session, or reports that a task is finished or missed.
---

# Work through today

Before you start, read `${CLAUDE_PLUGIN_ROOT}/references/coaching-rules.md`. For commands and JSON formats, read `${CLAUDE_PLUGIN_ROOT}/references/engine.md`. `coach` below means `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/coach.py"`.

1. Run `coach today`. Show the tasks in order and the total time. Mention overdue tasks once, without blame.
2. Ask how much time they have. If it is less than planned, choose the most valuable tasks: tests first, then critical skills.
3. Help with each task:
   - **learn**: teach it in small steps with an example from their own background, then have them explain it back.
   - **practise**: set problems one at a time and mark each. Give a hint before an answer.
   - **build**: agree the smallest finished version, then review what they made. They write it; you review it.
   - **recall**: ask three questions from memory, with no notes.
   - **checkpoint**: at least two new questions at and just below the required level, marked as in the `screen` skill. Record with `"kind": "checkpoint"`.
   - **mock**: follow the `mock` skill. **career**: follow `apply` or `stories`.
   - **review**: follow the `review` skill.
4. Close each task with `coach done T012 --minutes 50`, using the real time. Real times teach the planner their pace. Record a test before closing it.
5. End with one thing they did well, one thing to fix, and what comes next.

If more than five tasks are overdue, follow the `review` skill before adding more work.
