"""Rank career areas on fit with the person and on sourced market evidence."""

from . import rules
from .store import CoachError, day, need, number, slug


def clean_area(raw, today):
    need(raw, "name", "fit", "market", where="area")
    name = raw["name"]
    fit = {}
    for factor in rules.FIT_WEIGHTS:
        fit[factor] = number(raw["fit"].get(factor), 0, 5, f"{name}: fit.{factor}")
    market = {}
    for factor in rules.MARKET_WEIGHTS:
        entry = raw["market"].get(factor) or {"score": None}
        if entry.get("score") is None:
            market[factor] = {"score": None, "evidence": []}
            continue
        number(entry["score"], 0, 5, f"{name}: market.{factor}")
        evidence = entry.get("evidence") or []
        if not evidence:
            raise CoachError(
                f"{name}: market.{factor} has a score but no source. Add evidence, "
                "or set the score to null if it was not researched.")
        for item in evidence:
            need(item, "claim", "url", "date", where=f"{name}: market.{factor} evidence")
            if not str(item["url"]).startswith(("https://", "http://")):
                raise CoachError(f"{name}: {item['url']!r} is not a web address.")
            if day(item["date"], f"{name}: evidence date") > today:
                raise CoachError(f"{name}: evidence dated {item['date']} is in the future.")
        market[factor] = {"score": entry["score"], "evidence": evidence}
    return {"id": slug(raw.get("id") or name), "name": name, "fit": fit, "market": market,
            "roles": raw.get("roles", []), "why": raw.get("why", ""),
            "watch_out": raw.get("watch_out", "")}


def score(area, today):
    """Return fit, market and overall scores out of 100, plus how complete the evidence is."""
    fit = sum(area["fit"][f] * w for f, w in rules.FIT_WEIGHTS.items()) / 5
    known = {f: w for f, w in rules.MARKET_WEIGHTS.items() if area["market"][f]["score"] is not None}
    market = None
    if known:
        market = sum(area["market"][f]["score"] * w for f, w in known.items()) / sum(known.values()) * 20
    stale = [e["claim"] for m in area["market"].values() for e in m["evidence"]
             if (today - day(e["date"])).days > rules.EVIDENCE_STALE_DAYS]
    covered = sum(known.values())
    coverage = "full" if covered == 100 and not stale else "partial" if covered >= 65 else "thin"
    # With no market research there is nothing to blend, so fit alone would
    # look better than it is. Rank such an area on half its fit score.
    overall = (rules.FIT_SHARE * fit + (1 - rules.FIT_SHARE) * market
               if market is not None else fit / 2)
    return {"id": area["id"], "name": area["name"], "fit": round(fit),
            "market": None if market is None else round(market), "overall": round(overall),
            "coverage": coverage, "stale_sources": stale,
            "not_researched": [f for f in rules.MARKET_WEIGHTS if f not in known]}


def set_areas(state, raw_areas, today):
    if not isinstance(raw_areas, list) or len(raw_areas) < 2:
        raise CoachError("Give a JSON list of at least two career areas to compare.")
    areas = [clean_area(a, today) for a in raw_areas]
    ids = [a["id"] for a in areas]
    if len(set(ids)) != len(ids):
        raise CoachError("Two areas have the same name.")
    state["areas"] = areas


def ranked(state, today):
    return sorted((score(a, today) for a in state["areas"]), key=lambda s: -s["overall"])
