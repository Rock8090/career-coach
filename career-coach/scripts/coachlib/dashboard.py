"""One self-contained HTML page: readiness, skills, this week, tests."""

from datetime import timedelta
from html import escape

from . import rules
from .areas import ranked
from .jobs import funnel
from .progress import readiness, tasks_on
from .store import day

STYLE = """
:root{color-scheme:light;--page:#f6f6f5;--card:#fff;--ink:#191919;--soft:#666;--line:#e4e4e2;--blue:#257de0;--track:#cce3fd}
@media (prefers-color-scheme:dark){:root{color-scheme:dark;--page:#111;--card:#191919;--ink:#efefef;--soft:#9c9c9c;--line:#333;--blue:#338ced;--track:#23364b}}
*{box-sizing:border-box}body{margin:0;background:var(--page);color:var(--ink);font:16px/1.5 system-ui,sans-serif}
main{max-width:960px;margin:auto;padding:32px 16px}h1{font-size:28px;line-height:1.2;margin:0 0 4px}h2{font-size:18px;margin:0 0 12px}
p{margin:0 0 12px}.soft{color:var(--soft)}.card{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:20px;margin-top:16px}
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:16px;margin-top:24px}.stats .card{margin:0}
.big{font-size:32px;font-weight:600;line-height:1.2}ul{margin:0;padding-left:20px}
.skill{display:grid;grid-template-columns:minmax(110px,220px) 1fr 84px;gap:12px;align-items:center;margin:10px 0}
.bar{position:relative;height:14px;background:var(--track);border-radius:0 4px 4px 0}.bar i{display:block;height:100%;background:var(--blue);border-radius:0 4px 4px 0}
.bar b{position:absolute;top:-4px;bottom:-4px;width:2px;background:var(--ink)}.num{text-align:right;font-variant-numeric:tabular-nums}
.wide{overflow-x:auto}table{border-collapse:collapse;width:100%}th,td{text-align:left;padding:8px 12px 8px 0;border-bottom:1px solid var(--line);vertical-align:top}
th{font-weight:600;color:var(--soft)}svg{display:block;width:100%;min-width:560px;height:auto}svg text{fill:var(--soft);font-size:12px}svg .end{fill:var(--ink);font-weight:600;font-size:14px}
circle.hit{fill:transparent}circle.dot{fill:var(--blue);stroke:var(--card);stroke-width:2}
@media(max-width:520px){.skill{grid-template-columns:1fr 70px}.skill .bar{grid-column:1/-1;grid-row:2}}
"""


def trend(log):
    """Readiness over time, spaced by date, with the target as a dashed line."""
    if len(log) < 2:
        return "<p class='soft'>The trend appears after your second test or review.</p>"
    width, height, left, right, top, bottom = 900, 240, 36, 60, 16, 28
    first, last = day(log[0]["date"]), day(log[-1]["date"])
    span = max(1, (last - first).days)

    def x(when):
        return left + (day(when) - first).days / span * (width - left - right)

    def y(score):
        return top + (100 - score) / 100 * (height - top - bottom)

    out = [f"<svg viewBox='0 0 {width} {height}' role='img' aria-label='Readiness from "
           f"{log[0]['score']} to {log[-1]['score']} out of 100'>"]
    for tick in (0, 50, 100):
        out.append(f"<line x1='{left}' x2='{width - right}' y1='{y(tick)}' y2='{y(tick)}' stroke='var(--line)'/>"
                   f"<text x='{left - 8}' y='{y(tick) + 4}' text-anchor='end'>{tick}</text>")
    goal = y(rules.READY_SCORE)
    out.append(f"<line x1='{left}' x2='{width - right}' y1='{goal}' y2='{goal}' stroke='var(--soft)' "
               f"stroke-width='1.5' stroke-dasharray='6 4'/><text x='{left + 4}' y='{goal - 6}'>Target {rules.READY_SCORE}</text>")
    points = " ".join(f"{x(e['date']):.1f},{y(e['score']):.1f}" for e in log)
    out.append(f"<polyline points='{points}' fill='none' stroke='var(--blue)' stroke-width='2' stroke-linejoin='round'/>")
    for entry in log:
        cx, cy = f"{x(entry['date']):.1f}", f"{y(entry['score']):.1f}"
        out.append(f"<g><circle class='dot' cx='{cx}' cy='{cy}' r='5'/><circle class='hit' cx='{cx}' cy='{cy}' r='14'>"
                   f"<title>{entry['date']}: {entry['score']}</title></circle></g>")
    out.append(f"<text class='end' x='{width - right + 10}' y='{y(log[-1]['score']) + 5:.1f}'>{log[-1]['score']}</text>"
               f"<text x='{left}' y='{height - 6}'>{log[0]['date']}</text>"
               f"<text x='{width - right}' y='{height - 6}' text-anchor='end'>{log[-1]['date']}</text></svg>")
    return "".join(out)


def table(headers, rows):
    head = "".join(f"<th>{escape(h)}</th>" for h in headers)
    body = "".join("<tr>" + "".join(f"<td>{escape(str(c))}</td>" for c in row) + "</tr>" for row in rows)
    return f"<div class='wide'><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>"


def card(title, body):
    return f"<section class='card'><h2>{escape(title)}</h2>{body}</section>"


def build(state, today):
    goal, ready = state["goal"], readiness(state)
    left = (day(goal["deadline"]) - today).days if goal else None
    done = sum(t["status"] == "done" for t in state["tasks"])
    stats = [("Readiness", f"{ready['score']} / 100", ready["band"].capitalize()),
             ("Days left", max(0, left) if goal else "Not set", f"Deadline {goal['deadline']}" if goal else ""),
             ("Tasks done", done, f"of {len(state['tasks'])} planned"),
             ("Mocks taken", sum(t["kind"] in ("quiz", "technical", "behavioural", "mixed") for t in state["tests"]), "")]
    tiles = "".join(f"<div class='card'><div class='soft'>{a}</div><div class='big'>{b}</div>"
                    f"<div class='soft'>{c}</div></div>" for a, b, c in stats)
    out = [f"<div class='stats'>{tiles}</div>", card("Readiness over time", f"<div class='wide'>{trend(state['readiness_log'])}</div>")]
    if ready["blockers"]:
        out.append(card("What stands between you and ready",
                        "<ul>" + "".join(f"<li>{escape(b)}</li>" for b in ready["blockers"]) + "</ul>"))
    if state["skills"]:
        rows = []
        for s in sorted(state["skills"], key=lambda s: -s["weight"]):
            now = s["current"] or 0
            shown = "Not tested" if s["current"] is None else f"{now:g} of {s['required']:g}"
            rows.append(f"<div class='skill'><span>{escape(s['name'])}{' (critical)' if s['critical'] else ''}</span>"
                        f"<span class='bar' title='{shown}'><i style='width:{now * 20:g}%'></i>"
                        f"<b style='left:calc({s['required'] * 20:g}% - 2px)'></b></span><span class='num'>{shown}</span></div>")
        out.append(card("Skills", "<p class='soft'>Tested level out of 5. The upright mark is the level the role needs.</p>"
                        + "".join(rows)))
    week = tasks_on(state, today, today + timedelta(6))
    if week:
        out.append(card("Next seven days", table(["Date", "Task", "Minutes", "Status"],
                        [(f"{day(t['date']):%a %d %b}", f"{t['id']} {t['title']}", t["minutes"],
                          "To do" if t["status"] == "todo" else t["status"].capitalize()) for t in week])))
    if state["tests"]:
        out.append(card("Tests and mocks", table(["Date", "Test", "Score", "Work on next"],
                        [(t["date"], t["title"], f"{t['score']}%", t["next_focus"]) for t in reversed(state["tests"])])))
    if state.get("jobs"):
        reached = funnel(state)
        out.append(card("Applications", table(["Applied", "Screen", "Interview", "Offer"], [list(reached.values())])))
    if state["areas"]:
        out.append(card("Career areas compared", table(["Area", "Overall", "Fit", "Market", "Confidence"],
                        [(a["name"], a["overall"], a["fit"], "Not researched" if a["market"] is None else a["market"],
                          a["confidence"]) for a in ranked(state, today)])))
    title = escape(goal["role"]) if goal else "Career Coach"
    return (f"<!doctype html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' "
            f"content='width=device-width,initial-scale=1'><title>{title}: progress</title><style>{STYLE}</style></head>"
            f"<body><main><h1>{title}</h1><p class='soft'>Updated {today.isoformat()}</p>{''.join(out)}</main></body></html>")
