"""Job applications, interview stories and offers."""

from . import rules
from .store import CoachError, day, need, number, slug

CLOSED = ("accepted", "rejected", "withdrawn")


def upsert_job(state, raw, today):
    need(raw, "company", "role", where="job")
    jobs = state.setdefault("jobs", [])
    jid = slug(raw.get("id") or f"{raw['company']} {raw['role']}")
    job = next((j for j in jobs if j["id"] == jid), None)
    if job is None:
        job = {"id": jid, "stage": "saved", "history": []}
        jobs.append(job)
    stage = raw.get("stage", job["stage"])
    if stage not in rules.JOB_STAGES:
        raise CoachError(f"Stage must be one of: {', '.join(rules.JOB_STAGES)}.")
    if raw.get("next_date"):
        day(raw["next_date"], "next_date")
    if stage != job["stage"] or not job["history"]:
        job["history"].append({"stage": stage, "date": today.isoformat()})
    for field in ("company", "role", "url", "match", "gaps", "next_action", "next_date", "notes"):
        if field in raw:
            job[field] = raw[field]
    job["stage"] = stage
    return job


def jobs_due(state, today):
    return [j for j in state.get("jobs", []) if j["stage"] not in CLOSED
            and j.get("next_date") and j["next_date"] <= today.isoformat()]


def funnel(state):
    """How many applications ever reached each stage."""
    reached = {s: 0 for s in ("applied", "screen", "interview", "offer")}
    order = rules.JOB_STAGES
    for job in state.get("jobs", []):
        best = max((order.index(h["stage"]) for h in job["history"] if h["stage"] in order[:6]), default=0)
        for stage in reached:
            reached[stage] += best >= order.index(stage)
    return reached


def upsert_story(state, raw):
    need(raw, "title", "situation", "action", "result", "shows", where="story")
    stories = state.setdefault("stories", [])
    sid = slug(raw.get("id") or raw["title"])
    story = {"id": sid, "title": raw["title"], "situation": raw["situation"],
             "action": raw["action"], "result": raw["result"], "shows": raw["shows"],
             "learned": raw.get("learned", ""),
             "strength": number(raw.get("strength", 3), 1, 5, "story strength")}
    stories[:] = [s for s in stories if s["id"] != sid] + [story]
    return story


def compare_offers(raw):
    """Weighted comparison; factors are 0 to 5 scores the person agrees with."""
    need(raw, "offers", where="offers")
    weights = raw.get("weights") or rules.OFFER_WEIGHTS
    total = sum(number(w, 0, 100, f"weight {f}") for f, w in weights.items())
    if not total:
        raise CoachError("Offer weights add up to zero.")
    rows = []
    for offer in raw["offers"]:
        need(offer, "name", "scores", where="offer")
        points = {f: number(offer["scores"].get(f), 0, 5, f"{offer['name']}: {f}") for f in weights}
        rows.append({"name": offer["name"], "scores": points,
                     "total": round(sum(points[f] * w for f, w in weights.items()) / total * 20)})
    rows.sort(key=lambda r: -r["total"])
    close = len(rows) > 1 and rows[0]["total"] - rows[1]["total"] < 5
    return {"weights": weights, "offers": rows, "too_close_to_call": close}
