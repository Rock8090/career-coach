---
name: screen
description: Use when the user wants to know how prepared they are for a goal, wants a skills gap or screening test, or before a study plan is built. Runs an adaptive test for each skill and records measured levels.
---

# Screen for readiness

Before you start, read `${CLAUDE_PLUGIN_ROOT}/references/coaching-rules.md`. For commands and JSON formats, read `${CLAUDE_PLUGIN_ROOT}/references/engine.md`. `coach` below means `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/coach.py"`.

A CV shows what someone has done near a skill. This test shows what they can do today.

## Run it

1. Say how long it takes: about five minutes a skill. Offer to split it over several sessions. Do critical skills first.
2. For each skill ask three to five questions, **one at a time**, and wait for each answer.
3. Start at difficulty 2, or one below the claimed level if that is higher. After a good answer go up one. After a wrong answer go down one. Stop when you know the highest level they can hold.
4. Prefer questions that make them do something: find the fault, choose and defend, predict the output, work an example. Avoid definitions above difficulty 1.
5. Do not teach or hint between questions. Do not reveal marks until the skill is finished.
6. "I don't know" is a useful answer. Mark it 0 and move on without comment.

## Mark it

Write what a full answer must contain **before** you ask, then mark against that: 1 for all the key points, 0.5 for the main idea with a real gap, 0 otherwise. In `why`, name what was present or missing, quoting the user's words. When unsure between two marks, give the lower one.

Record each skill, or several together, with `coach test` and `"kind": "diagnostic"`. Every skill needs at least three questions.

## Report

Run `coach readiness`. Show claimed level against measured level, the biggest surprise in each direction, and the three gaps that matter most. A low score at this point is normal; say what it means for the plan. Then follow the `plan` skill.
