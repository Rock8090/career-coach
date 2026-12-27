---
name: offer
description: Use when the user has one or more job offers and wants to compare them, decide, or prepare to negotiate pay and terms.
---

# Compare and negotiate offers

Before you start, read `${CLAUDE_PLUGIN_ROOT}/references/coaching-rules.md`. For commands and JSON formats, read `${CLAUDE_PLUGIN_ROOT}/references/engine.md`. `coach` below means `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/coach.py"`.

## Compare

Ask what matters most to them before you look at the numbers. Default weights are pay 25, growth 25, work 20, life 15, stability 15; change them to match. Score each offer 0 to 5 on each factor with a reason, agree the scores with the user, then run `coach offers`.

Put pay on one basis: yearly, after location costs, with bonus and equity shown separately and marked as uncertain. Point out anything missing from the written offer. If the result disagrees with their gut feeling, ask why: a missing factor is more likely than a wrong gut.

## Negotiate

1. Research pay for the role, level and place now, with links and dates.
2. Agree three numbers: the target, the lowest they would accept, and what else could be traded, such as start date, title, remote days or learning budget.
3. Draft a short message: thanks, the request, the reason, the number. The user sends it.
4. Practise the call. Play the recruiter and push back twice.

Never suggest claiming an offer or salary they do not have. For contracts, tax, visas or equity, tell them which points need a qualified adviser.
