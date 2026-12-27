---
name: mock
description: Use when the user wants a mock test, mock interview, practice questions with a score, or feedback on interview answers. Runs it under realistic conditions, scores each answer and updates their measured levels.
---

# Mock test or interview

Before you start, read `${CLAUDE_PLUGIN_ROOT}/references/coaching-rules.md`. For commands and JSON formats, read `${CLAUDE_PLUGIN_ROOT}/references/engine.md`. `coach` below means `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/coach.py"`.

## Set up

Pick the kind from today's plan or the user's request:

| Kind | Format |
|---|---|
| `quiz` | 10 to 15 test questions of mixed difficulty, 45 minutes |
| `technical` | 4 to 6 questions with follow-ups, including one design or case problem |
| `behavioural` | 4 to 6 questions about real past events |
| `mixed` | Full interview: opening, technical, behavioural, their questions to you |

If the coaching file has a job application in progress, base the questions on that advert. For academic roles, use a research talk with panel questions, or a viva. Give at least half the questions to weak and critical skills. Do not repeat a question from an earlier test.

## Run it

Stay in role. Ask one question at a time. Give no feedback, praise or hints until the end. Follow up as an interviewer would: ask what *they* did, ask for the number, ask what would break. Include one question they will not expect.

Ask the user to answer aloud if they can, and paste or dictate the words.

## Score it

Mark every answer on four parts from 0 to 5, using the guide in `${CLAUDE_PLUGIN_ROOT}/references/scoring.md`. Quote the words that earned or lost the marks. Score the answer given, not the one you know they could give. For `quiz`, use `mark` and `difficulty`.

Record with `coach test`. Each question is tied to one skill, so behavioural questions need a communication or interview skill in the map. Put the single most useful thing to work on in `next_focus`.

## Give feedback

1. Ask how they think it went before you show the score.
2. Show the score, then the change in each skill.
3. Give the strongest answer and why it worked.
4. Take the weakest answer. Show what was missing, have them try again, and compare. Do not record the second try.
5. Say whether this performance would probably pass, with the reason. Do not soften it.

Run `coach readiness` and close the task.
