#!/usr/bin/env python3
"""Record moneyline movement. Runs every 5 minutes from update-odds.yml.

    history.json   { "bouts": { "<id>": { "red": "Name", "blue": "Name", "points": [[t, red_ml, blue_ml, "source"], ...] } } }

A point is appended ONLY when the line differs from the last stored point, so the file stays small
and the chart draws a dot exactly where the line moved. The first reading of a bout is also stored (the
starting dot). Tracking is limited to the 7 days before the event start and stops once the event begins.

Line sources, tried in order, first one that has the bout wins:
  1. ESPN scoreboard odds     (free, no key; whether UFC bouts carry odds there is UNVERIFIED)
  2. Polymarket               (free, no key; implied probability converted to a moneyline)
  3. The Odds API             (needs ODDS_API_KEY; free plan is 500 credits/month so it is throttled)
"""
import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (DATA, get_json, iso, last_name, load_json, ml_to_prob, norm, now_utc, parse_iso,  # noqa: E402
                    prob_to_ml, save_json, to_ml)
from fetch_card import dig  # noqa: E402

WINDOW_DAYS = 7
ODDS_API = "https://api.the-odds-api.com/v4/sports/mma_mixed_martial_arts/odds/?regions=us&markets=h2h&oddsFormat=american&apiKey=%s"
ODDS_MIN_GAP_MIN = int(os.environ.get("ODDS_API_MIN_GAP_MIN", "90"))   # ~16 calls/day => ~490/month if used all month
ESPN = "https://site.api.espn.com/apis/site/v2/sports/mma/ufc/scoreboard"
POLY = "https://gamma-api.polymarket.com/public-search?q=%s&limit_per_type=5"


def same(a, b):
    """Name match tolerant of middle names / suffixes: same last name and same first initial."""
    na, nb = norm(a).split(), norm(b).split()
    return bool(na and nb and na[-1] == nb[-1] and na[0][0] == nb[0][0])


# ---------------------------------------------------------------- sources
def src_espn(bouts):
    got = {}
    try:
        js = get_json(ESPN)
    except Exception as e:
        print("  espn: %s" % e)
        return got
    for ev in js.get("events", []):
        for c in ev.get("competitions", []):
            cs = c.get("competitors") or []
            if len(cs) != 2:
                continue
            names = [dig(x, "athlete", "displayName") or "" for x in cs]
            odds = (c.get("odds") or [None])[0] or {}
            ml = []
            for k in ("awayTeamOdds", "homeTeamOdds"):  # ESPN's generic field names; not verified for MMA
                ml.append(to_ml(dig(odds, k, "moneyLine")))
            if None in ml:
                ml = [to_ml(dig(x, "odds", "moneyLine")) for x in cs]
            if None in ml:
                continue
            for b in bouts:
                if same(b["red"]["name"], names[0]) and same(b["blue"]["name"], names[1]):
                    got[b["id"]] = (ml[0], ml[1], "ESPN")
                elif same(b["red"]["name"], names[1]) and same(b["blue"]["name"], names[0]):
                    got[b["id"]] = (ml[1], ml[0], "ESPN")
    return got


def src_polymarket(bouts):
    got = {}
    for b in bouts:
        q = "%s %s" % (last_name(b["red"]["name"]), last_name(b["blue"]["name"]))
        try:
            js = get_json(POLY % q.replace(" ", "%20"), timeout=15, tries=1)
        except Exception as e:
            print("  polymarket %s: %s" % (b["id"], e))
            continue
        for ev in js.get("events", []) or []:
            for m in ev.get("markets", []) or []:
                try:
                    outs = json.loads(m["outcomes"]) if isinstance(m.get("outcomes"), str) else m.get("outcomes")
                    prices = json.loads(m["outcomePrices"]) if isinstance(m.get("outcomePrices"), str) else m.get("outcomePrices")
                    p = [float(x) for x in prices]
                except Exception:
                    continue
                if not outs or len(outs) != 2 or not (0.02 < p[0] < 0.98):
                    continue
                if same(b["red"]["name"], outs[0]) and same(b["blue"]["name"], outs[1]):
                    pr, pb = p
                elif same(b["red"]["name"], outs[1]) and same(b["blue"]["name"], outs[0]):
                    pb, pr = p
                else:
                    continue
                tot = pr + pb
                if tot <= 0:
                    continue
                got[b["id"]] = (prob_to_ml(pr / tot), prob_to_ml(pb / tot), "Polymarket")
                break
            if b["id"] in got:
                break
    return got


def src_oddsapi(bouts, state):
    key = os.environ.get("ODDS_API_KEY")
    got = {}
    if not key:
        return got
    last = state.get("odds_api_last")
    if last and (now_utc() - parse_iso(last)).total_seconds() < ODDS_MIN_GAP_MIN * 60:
        return got
    try:
        js = get_json(ODDS_API % key)
    except Exception as e:
        print("  oddsapi:", re.sub(r"apiKey=\w+", "apiKey=***", str(e)))
        return got
    state["odds_api_last"] = iso(now_utc())
    for g in js:
        h, a = g.get("home_team", ""), g.get("away_team", "")
        for b in bouts:
            if same(b["red"]["name"], h) or same(b["red"]["name"], a):
                if not (same(b["blue"]["name"], h) or same(b["blue"]["name"], a)):
                    continue
                # median of all bookmakers' prices for each fighter, so one book's glitch does not move the chart
                pr, pb = [], []
                for bk in g.get("bookmakers", []):
                    for mk in bk.get("markets", []):
                        if mk.get("key") != "h2h":
                            continue
                        for o in mk.get("outcomes", []):
                            v = to_ml(o.get("price"))
                            if v is None:
                                continue
                            (pr if same(b["red"]["name"], o.get("name", "")) else pb).append(v)
                if pr and pb:
                    mr, mb = sorted(pr)[len(pr) // 2], sorted(pb)[len(pb) // 2]
                    got[b["id"]] = (mr, mb, "Odds API (median of %d books)" % len(pr))
    return got


# ---------------------------------------------------------------- main
def main():
    card = load_json(DATA / "card.json")
    if not card:
        print("no card.json yet; nothing to track")
        return
    start = parse_iso(card["event"]["start"])
    now = now_utc()
    if now >= start:
        print("event has started; tracking stopped")
        return
    if (start - now).days >= WINDOW_DAYS and os.environ.get("SB_FORCE") != "1":
        print("more than %d days out; tracking has not started" % WINDOW_DAYS)
        return
    bouts = card["bouts"]
    hist = load_json(DATA / "history.json", {"bouts": {}})
    state = load_json(DATA / "tracker_state.json", {})
    pending = {b["id"]: b for b in bouts}
    found = {}
    for fn in (src_espn, src_polymarket):
        todo = [b for i, b in pending.items() if i not in found]
        if not todo:
            break
        found.update(fn(todo))
    todo = [b for i, b in pending.items() if i not in found]
    if todo:
        found.update(src_oddsapi(todo, state))
    t = iso(now)
    added = 0
    for bid, (r, bl, src) in found.items():
        b = pending[bid]
        h = hist["bouts"].setdefault(bid, {"red": b["red"]["name"], "blue": b["blue"]["name"], "points": []})
        pts = h["points"]
        if not pts or (pts[-1][1], pts[-1][2]) != (r, bl):
            pts.append([t, r, bl, src])
            added += 1
    hist["updated"] = t
    hist["checked"] = len(found)
    hist["event_start"] = card["event"]["start"]
    save_json(DATA / "history.json", hist)
    save_json(DATA / "tracker_state.json", state)
    print("%s: lines found for %d/%d bouts, %d changes recorded" % (t, len(found), len(bouts), added))


if __name__ == "__main__":
    main()
