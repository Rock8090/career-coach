---
name: roadmap
description: Use when the user has chosen a career area or role and wants a roadmap to it by a date or within a duration such as 3 or 6 months. Sets the goal, maps the skills the role needs and checks whether the deadline is realistic.
---

# Build the roadmap

Before you start, read `${CLAUDE_PLUGIN_ROOT}/references/coaching-rules.md`. For commands and JSON formats, read `${CLAUDE_PLUGIN_ROOT}/references/engine.md`. `coach` below means `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/coach.py"`.

## 1. Set the goal

You need the role, the end date, the real hours per week, study days, and any days off. Turn "six months" into a date and repeat it back. Ask for the hours they managed last month, not the hours they hope for. Save with `coach goal`.

## 2. Map the skills

Collect five to ten current job adverts for the role in their location, from the web or from the user. Note which skills come up and how often. If you cannot get live adverts, say the map is unverified and ask the user to paste some.

Write 6 to 12 skills. For each one set:

- `weight` 1 to 5, from how often adverts ask for it
- `required` level, using the level guide in `engine.md`
- `critical` for the two to four that would end an interview if weak
- `claimed` level, from their evidence only
- `needs`, for skills that must come first
- `learn`, `practise` and `build`: one concrete instruction each. Name a real resource only if you checked that it exists. `build` must leave something they can show.
- `source`: how many adverts asked for it

Include interview skills, not only technical ones. Save with `coach skills`.

## 3. Check the deadline

Run `coach feasibility`. Tell them the verdict plainly. If it is stretched or not realistic, give the options the engine lists and let them choose. Do not quietly lower the required levels to make it fit.

## 4. Show the roadmap

Present the stages in order: foundations, main skills, projects, final stretch. Give each a date range, what they will be able to do by the end, and how that will be tested. Say it is provisional until screening. Then follow the `screen` skill.
