# Engine commands

```
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/coach.py" [--dir FOLDER] [--json] COMMAND
```

If `${CLAUDE_PLUGIN_ROOT}` appears unreplaced here, use the full path shown in the skill you came from. On Windows use `python` if `python3` is missing. It needs Python 3.9 or later and nothing else. Run it from the user's own folder, not the plugin's. Data goes to `career-coach-data/state.json`; the previous version is kept as `state.backup.json`. Do not edit either by hand.

Commands marked JSON read a file, or standard input with `-`:

```
python3 ".../coach.py" test - <<'JSON'
{ ... }
JSON
```

| Command | What it does |
|---|---|
| `init` | Start a coaching file |
| `status` | Goal, readiness and next step. `--json` adds skills and applications |
| `profile` JSON | Save the background |
| `areas` JSON | Score and rank career areas |
| `goal` JSON | Save role, deadline and study time. Clears the plan |
| `skills` JSON | Save the whole skill map. Tested levels are kept for skills with the same name |
| `feasibility` | Is the deadline realistic, and what are the options |
| `test` JSON | Record a marked test or mock |
| `plan` | Build or rebuild dated tasks |
| `today`, `week` | Tasks |
| `done T001 --minutes 50`, `skip T001` | Close a task |
| `asset cv 1` | Application material: `cv`, `portfolio`, `profile`, `stories`, `applications`, as 0, 0.5 or 1 |
| `readiness` | Score out of 100 and what is missing |
| `review` | Last seven days, forecast and advice |
| `job` JSON, `story` JSON, `offers` JSON | Applications, interview stories, offer comparison |
| `dashboard`, `calendar` | Write `dashboard.html`, `plan.ics` |

## Skill levels

| Level | Can do |
|---|---|
| 1 | Explain the idea in their own words |
| 2 | Do it with guidance or an example |
| 3 | Do it alone on a normal problem |
| 4 | Choose between approaches, debug it, defend it under questioning |
| 5 | Lead others in it, and handle problems with no known answer |

Entry roles usually need 3 in core skills. Mid-level roles usually need 4 in the critical ones.

## Formats

**profile**: `education`, `experience` and `skills` are required; add anything else worth keeping.

```json
{"education": ["..."], "experience": ["..."],
 "skills": [{"name": "Python", "evidence": "..."}],
 "interests": ["..."], "constraints": {"location": "...", "minimum_pay": "..."},
 "vision": {"1_year": "...", "3_years": "...", "5_years": "..."}}
```

**areas**: a list of two or more. All fit factors are 0 to 5. A market score needs evidence; use `{"score": null}` if not researched.

```json
[{"name": "...", "why": "...", "watch_out": "...", "roles": ["..."],
  "fit": {"skills": 4, "experience": 3, "education": 5, "interest": 4},
  "market": {
    "demand_now": {"score": 4, "evidence": [{"claim": "...", "url": "https://...", "date": "2026-11-02"}]},
    "outlook": {"score": null}, "pay": {"score": null}, "entry": {"score": null}}}]
```

**goal**

```json
{"role": "...", "area": "name from areas, optional", "deadline": "2027-06-30",
 "hours_per_week": 12, "study_days": ["mon", "tue", "thu", "sat"], "days_off": ["2027-03-04"]}
```

**skills**: `effort` changes the study hours for this person: 0.5 for a close neighbour of something they know, 1.5 for a hard new field.

```json
[{"name": "...", "weight": 5, "required": 4, "critical": true, "claimed": 2,
  "needs": ["another skill"], "effort": 1, "source": "7 of 10 adverts",
  "learn": "...", "practise": "...", "build": "..."}]
```

**test**: `kind` is `diagnostic`, `checkpoint`, `quiz`, `technical`, `behavioural` or `mixed`. Test questions use `mark` (0, 0.5 or 1) and `difficulty` (1 to 5, matching the levels above). Interview answers use `scores`. A mock can hold both.

```json
{"kind": "technical", "title": "Mock 2", "next_focus": "...",
 "items": [
  {"skill": "...", "question": "...", "answer": "short quote", "why": "...",
   "scores": {"accuracy": 4, "depth": 3, "evidence": 3, "clarity": 4}},
  {"skill": "...", "question": "...", "answer": "...", "why": "...", "mark": 0.5, "difficulty": 3}]}
```

**job**: the same company and role updates the existing entry. Stages: `saved`, `applied`, `screen`, `interview`, `offer`, `accepted`, `rejected`, `withdrawn`.

```json
{"company": "...", "role": "...", "url": "https://...", "stage": "applied",
 "gaps": ["..."], "next_action": "...", "next_date": "2027-02-10"}
```

**story**

```json
{"title": "...", "situation": "...", "action": "...", "result": "...", "learned": "...",
 "shows": ["ownership"], "strength": 4}
```

**offers**: `weights` is optional.

```json
{"weights": {"pay": 25, "growth": 25, "work": 20, "life": 15, "stability": 15},
 "offers": [{"name": "...", "scores": {"pay": 4, "growth": 3, "work": 4, "life": 3, "stability": 4}}]}
```
