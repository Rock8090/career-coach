---
name: discover
description: Use when the user wants career area suggestions, asks which career or field suits them, or wants to know the current and future job market for their background. Compares areas on fit and on sourced market evidence.
---

# Suggest career areas

Before you start, read `${CLAUDE_PLUGIN_ROOT}/references/coaching-rules.md`. For commands and JSON formats, read `${CLAUDE_PLUGIN_ROOT}/references/engine.md`. `coach` below means `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/coach.py"`.

## 1. Learn the background

Ask for a CV, LinkedIn text or a description. Read it, then ask only for what is missing, one question at a time:

- what work they lose track of time doing, and what they want to stop doing
- where they can work, visa limits, and the lowest pay that works for them
- where they want to be in one, three and five years; if the answer sounds like what they think they *should* want, ask what they would choose if nobody were watching

Record each skill with the evidence behind it. A skill with no evidence is marked claimed. Save with `coach profile`.

## 2. Choose four to six areas to compare

Include at least one close to their current work, one that combines two of their strengths, and one stretch. Do not stop at the obvious job title. For a career change, name the experience that carries over and what would have to be rebuilt.

## 3. Research each market now

Follow `${CLAUDE_PLUGIN_ROOT}/references/market-research.md`. Search the web in this session. Never fill in market facts from memory. Each score needs a dated source; a factor you could not research is `null`.

## 4. Score and present

Run `coach areas`. Show the ranking table, then for each of the top three:

- why it fits, naming their own evidence
- demand now, and where it is heading over the next three to five years, with links
- how AI is changing the work
- typical first roles, and the main reason it might not work

The Sources column only says whether every factor has a recent source, not whether the sources are good. Say which ones are weak. If you inferred the interest scores, say so and check whether the order changes without them.

Say which one you would choose and why. If two are too close to separate, say so. The choice is theirs: ask which area they want and how long they can give it, then follow the `roadmap` skill.
