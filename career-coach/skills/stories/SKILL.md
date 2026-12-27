---
name: stories
description: Use when the user needs interview stories, STAR answers, help with 'tell me about a time' questions, or a short introduction of themselves.
---

# Interview stories

Before you start, read `${CLAUDE_PLUGIN_ROOT}/references/coaching-rules.md`. For commands and JSON formats, read `${CLAUDE_PLUGIN_ROOT}/references/engine.md`. `coach` below means `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/coach.py"`.

Aim for six to eight true stories that between them cover: hard problem, failure, disagreement, leading without authority, working under pressure, learning something fast, and the work they are proudest of.

1. Ask about a real event. Use their CV for prompts. One question at a time.
2. Find the parts people leave out: what was at stake, what *they* did rather than the team, what they decided against, the number at the end, and what they would do differently.
3. Write it in their own words, under two minutes when spoken. Do not add details they did not give.
4. Score its strength from 1 to 5: 5 means specific, measured, and could only be their story.
5. Save with `coach story`. `shows` lists the qualities it proves.

Then check coverage. Name the qualities with no story, and any story that is being used for everything.

For "tell me about yourself": now, how they got here, why this role. Sixty to ninety seconds. Test it by asking a follow-up.

When there are six stories of strength 3 or more, run `coach asset stories 1`.
