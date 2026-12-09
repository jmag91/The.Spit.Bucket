#!/usr/bin/env python3
"""Build data/archive.json: past cards with each fight's opening and closing line and, when the stats mirror has it, the result.

Reads data/events.json (written by track_odds.py every run), data/history.json, and the UFCStats mirror.
Results only appear after the mirror's daily refresh, so a fight from last night may show "result pending".
"""
import datetime as dt
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fighters as F  # noqa: E402
from common import DATA, iso, load_json, norm, now_utc, parse_iso, save_json  # noqa: E402


def key_of(name):
    p = norm(name).split()
    return (p[-1], p[0][0]) if p else ("", "")


def load_results():
    ev_dates = {}
    for r in F.rows(F.ensure_csv("ufc_event_details")):
        d = F.parse_date(r["DATE"], "%B %d, %Y")
        if d:
            ev_dates[r["EVENT"].strip()] = d
    res = {}
    for r in F.rows(F.ensure_csv("ufc_fight_results")):
        parts = r["BOUT"].strip().split(" vs. ")
        out = (r["OUTCOME"] or "").strip().split("/")
        if len(parts) != 2 or len(out) != 2:
            continue
        k = frozenset((key_of(parts[0]), key_of(parts[1])))
        res.setdefault(k, []).append({"date": ev_dates.get(r["EVENT"].strip()), "a": parts[0].strip(), "b": parts[1].strip(),
                                      "oa": out[0].strip(), "method": r["METHOD"].strip(), "round": r["ROUND"].strip(), "time": r["TIME"].strip()})
    return res


def result_for(red, blue, ev_date, res):
    for r in res.get(frozenset((key_of(red), key_of(blue))), []):
        if r["date"] and abs((r["date"] - ev_date).days) <= 2:
            if r["oa"] == "W":
                winner = r["a"]
            elif r["oa"] == "L":
                winner = r["b"]
            else:
                winner = None
            return {"winner": winner, "method": r["method"], "round": r["round"], "time": r["time"]}
    return None


def main():
    events = (load_json(DATA / "events.json", {"events": {}}) or {}).get("events", {})
    hist = (load_json(DATA / "history.json", {"bouts": {}}) or {}).get("bouts", {})
    now = now_utc()
    past = [e for e in events.values() if parse_iso(e["start"]) < now - dt.timedelta(hours=6)]
    out = {"built": iso(now), "events": []}
    if past:
        try:
            res = load_results()
        except Exception as e:
            print("results unavailable:", e)
            res = {}
        for e in sorted(past, key=lambda e: e["start"], reverse=True)[:12]:
            d = dt.date.fromisoformat(e["date"])
            bouts = []
            for b in e["bouts"]:
                pts = hist.get(b["id"], {}).get("points", [])
                bouts.append({"id": b["id"], "red": b["red"], "blue": b["blue"], "weight_class": b["weight_class"],
                              "open": pts[0][1:3] if pts else None, "close": pts[-1][1:3] if pts else None,
                              "changes": max(len(pts) - 1, 0), "points": [[p[0], p[1]] for p in pts][-60:],
                              "result": result_for(b["red"], b["blue"], d, res)})
            out["events"].append({"name": e["name"], "date": e["date"], "venue": e.get("venue"), "start": e["start"], "bouts": bouts})
    save_json(DATA / "archive.json", out)
    print("archive: %d past events" % len(out["events"]))


if __name__ == "__main__":
    main()
