---
name: apply
description: Use when the user shares a job advert or wants help with a job application: checking fit, tailoring a CV, a cover letter, outreach messages, tracking applications, or learning from a rejection or real interview.
---

# Apply

Before you start, read `${CLAUDE_PLUGIN_ROOT}/references/coaching-rules.md`. For commands and JSON formats, read `${CLAUDE_PLUGIN_ROOT}/references/engine.md`. `coach` below means `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/coach.py"`.

## Check the advert

Read it and split it into must-have, nice-to-have and filler. Compare each must-have with the measured levels in `coach status --json`. Give a verdict: apply now, apply after closing one named gap, or skip, with the reason. If the page shows the job has closed, say so. Save it with `coach job`, including `gaps` and a dated `next_action`.

If several adverts ask for something missing from the skill map, propose adding it.

## Tailor the CV

- Use only facts the user has given. Never invent or round up a number, title, date or skill. If a bullet needs a number, ask.
- Lead with the evidence for the advert's first three must-haves. Use the advert's own terms where they are true.
- One column, standard headings, no text in images, so that screening software can read it.
- Check every link works for someone who is not signed in.
- For academic posts keep publications, teaching and funding; do not cut to one page.

Finish with a list of what you changed and any claim they should be ready to defend. Ask them to defend one now.

## Messages

Cover letters and outreach stay short: why this employer, one proof, one request. Draft only; the user sends them.

## Track and learn

Update the stage with `coach job` whenever something happens. After a real interview, record the questions and answers the same day while they are fresh, and add the weak topics to the next mock. After a rejection, separate what the employer said from what you are guessing. After about ten applications, look at which stage they stop at: no replies points to the CV or the target, stopping after interviews points to practice.
