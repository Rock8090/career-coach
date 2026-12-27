# Career Coach

A Claude plugin that takes you from "what should I aim for?" to ready by a date you choose. It suggests career areas, builds a roadmap, tests where you really are, gives you daily tasks, runs scored mock interviews, and tells you honestly whether you are ready.

![Progress dashboard for an invented person, with readiness at 59 out of 100](docs/dashboard.png)

*The dashboard for Asha, the invented person in [the worked example](examples/demo.py).*

## How it works

| Step | Skill | What you get |
|---|---|---|
| 1. Choose | `discover` | Career areas ranked on your background and on today's and tomorrow's market, with a dated source for every market score |
| 2. Aim | `roadmap` | A target role, an end date, the skills real adverts ask for, and whether the time is enough |
| 3. Screen | `screen` | A short test for each skill, so the plan starts from what you can do, not what the CV says |
| 4. Plan | `plan` | Dated daily tasks, checkpoints, mocks and weekly reviews up to the deadline |
| 5. Work | `today` | Today's tasks, with teaching and practice |
| 6. Prove | `mock` | Mock tests and interviews, each answer scored on accuracy, depth, evidence and clarity |
| 7. Adjust | `review` | A weekly check, a finish forecast, and a new plan when life gets in the way |

`apply`, `stories` and `offer` help with adverts and CVs, interview stories, and comparing offers. `start` picks up where you left off.

## Install

In Claude Code:

```
/plugin marketplace add Rock8090/career-coach
/plugin install career-coach@career-coach
```

Then say *"Coach me. Here is my CV"* or run `/career-coach:start`. You need Python 3.9 or later; there is nothing else to install.

While this repository is private, your GitHub account must have access to it. To try a local copy, run `claude --plugin-dir ./career-coach` from the repository folder.

## Why there is an engine

Language models are good at asking, teaching and judging an answer. They are poor at keeping a six-month schedule consistent. So the work is split:

- **Claude** interviews you, researches the market, writes questions and marks answers.
- **A small Python engine** ranks areas, turns gaps into hours, builds the calendar, tracks progress and calculates readiness. The same inputs always give the same plan.

Some rules it enforces:

- **A market score needs a source.** Without one it is refused, or shown as not researched.
- **Ticking tasks does not raise your level.** Only a test does. The plan tests each skill about every ten study hours.
- **Hours that did not help do not count as progress.** If a checkpoint shows no improvement, at least half the gap stays in the plan.
- **It says when the deadline is unrealistic,** then works out what would fit: a later date, more hours, or fewer skills.
- **It learns your pace.** After five timed tasks, estimates follow how long things really take you.

```mermaid
flowchart LR
  A[discover] --> B[roadmap] --> C[screen] --> D[plan]
  D --> E[today] --> F[mock] --> G[review]
  G -->|gaps left| D
  G -->|ready| H[apply]
```

## See it run

```
python3 examples/demo.py
```

This plays eight weeks of coaching for an invented person and prints the real output of each step.

## What the numbers mean

Study hours per level, score weights and the readiness target of 75 are planning defaults, not research findings. They all sit in [`rules.py`](career-coach/scripts/coachlib/rules.py), so you can change them. Claude marks your answers and can be wrong; challenge a mark you disagree with. A readiness score does not predict a job offer.

## Your data

Everything is saved in a `career-coach-data` folder where you run it, on your machine, and that folder is ignored by git here. What you type goes to Claude like any other conversation. The coach never sends an application or a message for you.

## Development

```
python3 -m unittest discover -s tests
claude plugin validate ./career-coach --strict
```

## Licence

MIT. The projects that shaped this one are listed in [ACKNOWLEDGEMENTS.md](ACKNOWLEDGEMENTS.md).
