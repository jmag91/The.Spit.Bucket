"""Rule-based flags for a bout. Every flag says where it came from, and headline-based flags are worded as
"a headline mentions ..." because a headline is a lead to check, not a verified fact."""
import datetime as dt
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fighters as F  # noqa: E402

KEYWORDS = [
    ("weight", "Weight / weigh-in", ["missed weight", "misses weight", "missing weight", "weight miss", "overweight", "over the limit",
                                     "failed to make weight", "weight cut", "hospitalized", "catchweight", "catch weight"]),
    ("injury", "Injury / withdrawal", ["injury", "injured", "withdraws", "withdrawn", "pulled from", "pulls out", "out of the fight", "illness",
                                       "sick", "hospital", "torn ", "broken ", "surgery"]),
    ("replace", "Replacement / short notice", ["replaces", "replacement", "steps in", "stepping in", "step in", "short notice",
                                               "short-notice", "new opponent", "late replacement", "last-minute", "last minute"]),
]

# Approximate elevations in feet, for a simple "high altitude" note (rule of thumb: cardio can be affected above roughly 3,000 ft).
ALTITUDE = {"denver": 5280, "salt lake city": 4226, "mexico city": 7350, "albuquerque": 5312, "calgary": 3557,
            "colorado springs": 6035, "bogota": 8660, "bogotá": 8660, "johannesburg": 5750, "guadalajara": 5138, "sandy": 4500}

LEVEL_ORDER = {"red": 0, "amber": 1, "blue": 2, "green": 3, "neutral": 4}


def headline_flags(name, items):
    out = []
    used = set()
    for it in items or []:
        t = it["title"].lower()
        hits = [(key, label) for key, label, words in KEYWORDS if key not in used and any(w in t for w in words)]
        if not hits:
            continue
        used.update(k for k, _ in hits)   # one flag per headline, naming every topic it touches
        out.append({"level": "amber", "tag": " / ".join(l for _, l in hits), "text": "A headline mentions it for %s: %s" % (name, it["title"]),
                    "url": it["url"], "src": "%s, %s" % (it["source"] or "news", it["date"])})
    return out


def altitude_flag(venue):
    v = (venue or "").lower()
    for city, ft in ALTITUDE.items():
        if city in v:
            return {"level": "blue", "tag": "Altitude", "text": "Venue is in or near %s (about %s ft). Thin air can affect cardio; this is a rule of thumb, not a prediction." % (city.title(), format(ft, ",")),
                    "url": None, "src": "Venue text, approximate elevation table"}
    return None


def fighter_flags(p, side, bout, ev_date):
    nm = p["name"]
    ln = nm.split()[-1]
    P = F.pron(p.get("female") or F.is_female_wc(bout.get("weight_class")))
    out = []
    if not p["found"]:
        out.append({"level": "blue", "tag": "No UFC history", "text": "%s has no UFC fights in the stats source: a debut, or a spelling that doesn't match. Style numbers are skipped." % nm,
                    "url": None, "src": "UFCStats mirror"})
        return out
    note = F.weight_note(p, bout["weight_class"])
    if note["outside"]:
        out.append({"level": "amber", "tag": "Weight class", "text": "%s: %s" % (ln, note["text"]), "url": None, "src": "UFCStats mirror + card"})
    lf = p.get("last_fight_date")
    if lf and ev_date:
        days = (ev_date - dt.date.fromisoformat(lf)).days
        if days >= 300:
            out.append({"level": "amber", "tag": "Layoff", "text": "%s is coming off %d days without a fight." % (ln, days), "url": None, "src": "UFCStats mirror"})
        elif days <= 49:
            out.append({"level": "blue", "tag": "Quick turnaround", "text": "%s fought %d days before this event." % (ln, days), "url": None, "src": "UFCStats mirror"})
    age = p["tape"].get("age")
    if age and age >= 35:
        out.append({"level": "amber", "tag": "Age %s" % F.f1(age), "text": "%s is %s. Late-career fighters are worth checking for recent decline in the form and cardio sections." % (ln, F.f1(age)),
                    "url": None, "src": "UFCStats mirror"})
    d = p.get("durability") or {}
    if d.get("recent_ko"):
        out.append({"level": "amber", "tag": "Recent KO loss", "text": "%s was stopped by KO/TKO in one of %s last two fights." % (ln, P["his"]), "url": None, "src": "UFCStats mirror"})
    elif d.get("ko_losses", 0) >= 3:
        out.append({"level": "amber", "tag": "Durability", "text": "%s has been knocked out %d times in the UFC." % (ln, d["ko_losses"]), "url": None, "src": "UFCStats mirror"})
    c = p.get("cardio")
    if c and c["label"] == "Fades late":
        out.append({"level": "amber", "tag": "Fades late", "text": "%s lands %d%% as many strikes in rounds 3+ as in round 1 (%d fights)." % (ln, round(c["ratio"] * 100), c["fights"]),
                    "url": None, "src": "UFCStats mirror, round-by-round"})
    elif c and c["label"] == "Holds pace":
        out.append({"level": "green", "tag": "Holds pace", "text": "%s keeps %s output in later rounds (%d%% of round-1 volume, %d fights)." % (ln, P["his"], round(c["ratio"] * 100), c["fights"]),
                    "url": None, "src": "UFCStats mirror, round-by-round"})
    s = p.get("sos")
    if s and s["label"] == "Light":
        out.append({"level": "blue", "tag": "Light schedule", "text": "%s's opponents have won %d%% of their UFC fights on average, so %s record may flatter %s." % (ln, round(s["avg_opp_win"] * 100), P["his"], P["him"]),
                    "url": None, "src": "UFCStats mirror"})
    elif s and s["label"] == "Tough":
        out.append({"level": "green", "tag": "Tough schedule", "text": "%s's opponents have won %d%% of their UFC fights on average; %d wins came over opponents with winning records." % (ln, round(s["avg_opp_win"] * 100), s["quality_wins"]),
                    "url": None, "src": "UFCStats mirror"})
    return out


def bout_flags(bout, red, blue, ev, news, manual, extra):
    ev_date = dt.date.fromisoformat(ev["date"])
    flags = []
    for side, p in (("red", red), ("blue", blue)):
        flags += fighter_flags(p, side, bout, ev_date)
        flags += headline_flags(p["name"], news.get(p["name"], []))
    alt = altitude_flag(ev.get("venue"))
    if alt:
        flags.append(alt)
    for pm in (extra or {}).get("prior", []):
        who = red["name"] if pm["res"] == "W" else blue["name"] if pm["res"] == "L" else None
        txt = "They have fought before (%s): %s." % (pm["date"] or "date n/a", ("%s won by %s" % (who, pm["method"].strip())) if who else "no winner (%s)" % pm["method"].strip())
        flags.append({"level": "blue", "tag": "Prior meeting", "text": txt, "url": None, "src": "UFCStats mirror"})
    tr, tb = red["tape"], blue["tape"]
    if tr.get("reach") and tb.get("reach") and abs(tr["reach"] - tb["reach"]) >= 3:
        longer = red if tr["reach"] > tb["reach"] else blue
        flags.append({"level": "neutral", "tag": "Reach", "text": "%s has a %d-inch reach advantage." % (longer["name"], abs(tr["reach"] - tb["reach"])), "url": None, "src": "UFCStats mirror"})
    m = (manual or {}).get("bouts", {}).get(bout["id"], {})
    wi = m.get("weigh_in")
    if wi:
        txt = "Weigh-in: %s %s lb, %s %s lb. %s" % (red["name"].split()[-1], wi.get("red", "?"), blue["name"].split()[-1], wi.get("blue", "?"), wi.get("note", ""))
        lvl = "red" if str(wi.get("result", "")).lower() in ("missed", "miss") else "green"
        flags.append({"level": lvl, "tag": "Weigh-in", "text": txt.strip(), "url": None, "src": "Entered by hand (manual.json)"})
    for mf in m.get("flags", []):
        flags.append({"level": mf.get("level", "blue"), "tag": mf.get("tag", "Note"), "text": mf.get("text", ""), "url": mf.get("url"), "src": "Entered by hand (manual.json)"})
    flags.sort(key=lambda f: LEVEL_ORDER.get(f["level"], 9))
    return flags
