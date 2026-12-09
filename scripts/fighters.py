#!/usr/bin/env python3
"""Fighter profiles and fight-style analysis from the free UFCStats CSV mirror
(github.com/Greco1899/scrape_ufc_stats, refreshed daily).

    python scripts/fighters.py            reads data/card.json, writes data/fighters.json

Everything here is computed from the fighter's UFC fights on file. The mirror only has UFC bouts,
so records are UFC records, and a fighter with no UFC history gets a profile marked found=False.
"""
import csv
import datetime as dt
import re
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import DATA, get, load_json, norm, save_json  # noqa: E402

MIRROR = "https://raw.githubusercontent.com/Greco1899/scrape_ufc_stats/main/"
CACHE = DATA / "cache"
NEEDED = ["ufc_event_details", "ufc_fight_results", "ufc_fight_stats", "ufc_fighter_tott"]

CLASSES = ["Women's Strawweight", "Women's Flyweight", "Women's Bantamweight", "Women's Featherweight",
           "Strawweight", "Flyweight", "Bantamweight", "Featherweight", "Lightweight", "Welterweight",
           "Middleweight", "Light Heavyweight", "Heavyweight", "Catch Weight", "Open Weight"]
ORDER = {"Strawweight": 115, "Women's Strawweight": 115, "Flyweight": 125, "Women's Flyweight": 125,
         "Bantamweight": 135, "Women's Bantamweight": 135, "Featherweight": 145, "Women's Featherweight": 145,
         "Lightweight": 155, "Welterweight": 170, "Middleweight": 185, "Light Heavyweight": 205, "Heavyweight": 265}


# ----------------------------------------------------------------- loading
def ensure_csv(name, max_age_h=12):
    p = CACHE / (name + ".csv")
    if p.exists() and time.time() - p.stat().st_mtime < max_age_h * 3600:
        return p
    try:
        st, body = get(MIRROR + name + ".csv", timeout=120, accept="text/csv")
        if st == 200 and not body[:6].lower().startswith(b"<!doct") and body[:5] != b"<html":
            CACHE.mkdir(parents=True, exist_ok=True)
            p.write_bytes(body)
            return p
        print("  %s: HTTP %s, using cache if present" % (name, st))
    except Exception as e:
        print("  %s: %s, using cache if present" % (name, e))
    if p.exists():
        return p
    raise RuntimeError("could not load " + name)


def rows(path):
    with open(path, encoding="utf-8", errors="replace", newline="") as f:
        yield from csv.DictReader(f)


def of(s):
    m = re.match(r"\s*(\d+)\s+of\s+(\d+)", s or "")
    return (int(m.group(1)), int(m.group(2))) if m else (0, 0)


def secs(s):
    m = re.fullmatch(r"\s*(\d+):(\d{2})\s*", s or "")
    return int(m.group(1)) * 60 + int(m.group(2)) if m else 0


def wc_norm(s):
    s = (s or "").replace("’", "'")
    for c in CLASSES:
        if c.lower() in s.lower():
            return c
    return None


def wc_base(c):
    return (c or "").replace("Women's ", "")


def is_female_wc(raw):
    """True if a weight-class string is a women's division (ESPN, UFCStats and UFC.com spellings)."""
    s = (raw or "").replace("\u2019", "'").lower()
    return bool(re.search(r"\bwom[ae]n|\bfemale|\bw\.?\s?(straw|fly|bantam|feather)|\bw(sw|fw|bw|flw)\b", s))


def canon_wc(c, female):
    """Gendered canonical name: 'Strawweight' + female -> "Women's Strawweight"; men never get the Women's prefix."""
    b = wc_base(c)
    if not b or b in ("Catch Weight", "Open Weight"):
        return b or None
    return ("Women's " + b) if female else b


def pron(female):
    return {"he": "she", "his": "her", "him": "her", "He": "She", "His": "Her"} if female else {"he": "he", "his": "his", "him": "him", "He": "He", "His": "His"}


def is_female_bout(bout, red=None, blue=None):
    """A bout is a women's bout if the weight class says so, or if either fighter's UFC history is at a women's division."""
    if is_female_wc(bout.get("weight_class")):
        return True
    return any(p and p.get("female") for p in (red, blue))


def method_kind(m):
    m = (m or "").strip().lower()
    if m.startswith("ko") or m.startswith("tko"):
        return "DOC" if "doctor" in m else "KO"
    if m.startswith("sub"):
        return "SUB"
    if m.startswith("decision"):
        return "DEC"
    return "OTHER"


def minutes(rounds_fmt, rnd, tm):
    """Fight length in minutes from '3 Rnd (5-5-5)', the ending round and the clock time."""
    m = re.search(r"\(([\d\-]+)\)", rounds_fmt or "")
    if not m:
        return None
    lens = [int(x) for x in m.group(1).split("-") if x.isdigit()]
    try:
        rnd = int(rnd)
    except Exception:
        return None
    if rnd < 1 or rnd > len(lens):
        return None
    return (sum(lens[:rnd - 1]) * 60 + secs(tm)) / 60.0 or None


def parse_date(s, fmt):
    try:
        return dt.datetime.strptime((s or "").strip(), fmt).date()
    except Exception:
        return None


# ----------------------------------------------------------------- profiles
def load_tables(wanted):
    ev_dates = {}
    for r in rows(ensure_csv("ufc_event_details")):
        d = parse_date(r["DATE"], "%B %d, %Y")
        if d:
            ev_dates[r["EVENT"].strip()] = d
    fights = defaultdict(list)
    keys = set()
    grec = defaultdict(lambda: {"w": 0, "l": 0, "d": 0})  # every UFC fighter's overall record, used for strength of schedule
    for r in rows(ensure_csv("ufc_fight_results")):
        parts = r["BOUT"].strip().split(" vs. ")
        if len(parts) != 2:
            continue
        a, b = parts[0].strip(), parts[1].strip()
        out = (r["OUTCOME"] or "").strip().split("/")
        if len(out) != 2:
            continue
        for who, code in ((a, out[0]), (b, out[1])):
            c = code.strip()
            grec[norm(who)]["w" if c == "W" else "l" if c == "L" else "d" if c == "D" else "d"] += 1 if c in ("W", "L", "D") else 0
        if norm(a) not in wanted and norm(b) not in wanted:
            continue
        ev = r["EVENT"].strip()
        keys.add((ev, r["BOUT"].strip()))
        for idx, (me, opp) in enumerate(((a, b), (b, a))):
            if norm(me) not in wanted:
                continue
            fights[norm(me)].append({
                "event": ev, "date": ev_dates.get(ev), "bout": r["BOUT"].strip(), "me": me, "opp": opp,
                "res": out[idx].strip(), "method": method_kind(r["METHOD"]), "method_raw": r["METHOD"].strip(),
                "round": r["ROUND"].strip(), "time": r["TIME"].strip(),
                "mins": minutes(r["TIME FORMAT"], r["ROUND"], r["TIME"]),
                "wc": wc_norm(r["WEIGHTCLASS"]), "title": "title" in r["WEIGHTCLASS"].lower()})
    stats = defaultdict(lambda: defaultdict(list))
    for r in rows(ensure_csv("ufc_fight_stats")):
        k = (r["EVENT"].strip(), r["BOUT"].strip())
        if k in keys:
            stats[k][norm(r["FIGHTER"])].append(r)
    tott = {}
    for r in rows(ensure_csv("ufc_fighter_tott")):
        tott.setdefault(norm(r["FIGHTER"]), []).append(r)
    return ev_dates, fights, stats, tott, grec


def sums(rs):
    o = Counter()
    for r in rs:
        for key, col in (("sig", "SIG.STR."), ("tot", "TOTAL STR."), ("td", "TD"), ("head", "HEAD"), ("body", "BODY"),
                         ("leg", "LEG"), ("dist", "DISTANCE"), ("clinch", "CLINCH"), ("ground", "GROUND")):
            l, a = of(r.get(col))
            o[key + "_l"] += l
            o[key + "_a"] += a
        o["kd"] += int(r["KD"]) if (r.get("KD") or "").isdigit() else 0
        o["sub"] += int(r["SUB.ATT"]) if (r.get("SUB.ATT") or "").isdigit() else 0
        o["ctrl"] += secs(r.get("CTRL"))
    return o


def pct(n, d):
    return n / d if d else None


def rates_for(fs, stats):
    """Per-minute / per-15 rates over the given fights (those that have round-by-round stats). Returns (rates|None, fights_used)."""
    mine, theirs = Counter(), Counter()
    mins, sf = 0.0, 0
    for f in fs:
        d = stats.get((f["event"], f["bout"]))
        if not d or not f["mins"]:
            continue
        a, b = d.get(norm(f["me"])), d.get(norm(f["opp"]))
        if not a or not b:
            continue
        mine += sums(a)
        theirs += sums(b)
        mins += f["mins"]
        sf += 1
    if not (sf and mins):
        return None, 0
    return {"slpm": mine["sig_l"] / mins, "acc": pct(mine["sig_l"], mine["sig_a"]),
            "sapm": theirs["sig_l"] / mins, "def": 1 - pct(theirs["sig_l"], theirs["sig_a"]) if theirs["sig_a"] else None,
            "td15": mine["td_l"] * 15 / mins, "tdacc": pct(mine["td_l"], mine["td_a"]),
            "tddef": 1 - pct(theirs["td_l"], theirs["td_a"]) if theirs["td_a"] else None,
            "sub15": mine["sub"] * 15 / mins, "ctrl": mine["ctrl"] / (mins * 60),
            "kd_pf": mine["kd"] / sf, "kd_abs_pf": theirs["kd"] / sf,
            "dist": pct(mine["dist_l"], mine["sig_l"]), "clinch": pct(mine["clinch_l"], mine["sig_l"]),
            "ground": pct(mine["ground_l"], mine["sig_l"]), "head": pct(mine["head_l"], mine["sig_l"]),
            "body": pct(mine["body_l"], mine["sig_l"]), "leg": pct(mine["leg_l"], mine["sig_l"])}, sf


def sos_for(fs, grec):
    """Strength of schedule: the average win rate of opponents (their overall UFC record, minus the bout against this fighter)."""
    vals, q = [], 0
    for f in fs:
        g = grec.get(norm(f["opp"]))
        if not g:
            continue
        w, l, d = g["w"], g["l"], g["d"]
        if f["res"] == "W":
            l -= 1
        elif f["res"] == "L":
            w -= 1
        elif f["res"] == "D":
            d -= 1
        tot = w + l + d
        if tot < 3 or min(w, l, d) < 0:
            continue
        wp = w / tot
        vals.append(wp)
        if f["res"] == "W" and tot >= 5 and wp >= 0.6:
            q += 1
    if len(vals) < 3:
        return None
    avg = sum(vals) / len(vals)
    return {"avg_opp_win": avg, "n": len(vals), "quality_wins": q,
            "label": "Tough" if avg >= 0.62 else "Solid" if avg >= 0.52 else "Light"}


def durability_for(fs, rates):
    kos = [f for f in fs if f["res"] == "L" and f["method"] == "KO"]
    return {"ko_losses": len(kos), "last_ko_loss": kos[0]["date"].isoformat() if kos and kos[0]["date"] else None,
            "recent_ko": any(f["res"] == "L" and f["method"] == "KO" for f in fs[:2]),
            "doc_losses": sum(1 for f in fs if f["res"] == "L" and f["method"] == "DOC"),
            "kd_abs_pf": rates["kd_abs_pf"] if rates else None}


def cardio_for(fs, stats):
    """Output in rounds 3+ versus round 1 (significant strikes landed), over fights where those rounds were completed."""
    r1s, lates = [], []
    for f in fs:
        d = stats.get((f["event"], f["bout"]))
        mine = d.get(norm(f["me"])) if d else None
        if not mine:
            continue
        end = int(f["round"]) if f["round"].isdigit() else 0
        if end < 3:
            continue
        byr = {}
        for r in mine:
            m = re.search(r"(\d+)", r.get("ROUND", ""))
            if m:
                byr[int(m.group(1))] = of(r.get("SIG.STR."))[0]
        late = [v for k, v in byr.items() if k >= 3 and (k < end or f["method"] == "DEC")]
        if 1 in byr and late:
            r1s.append(byr[1])
            lates.append(sum(late) / len(late))
    if len(lates) < 2 or sum(r1s) <= 0:
        return None
    ratio = sum(lates) / sum(r1s)
    return {"ratio": ratio, "fights": len(lates),
            "label": "Fades late" if ratio < 0.7 else "Holds pace" if ratio >= 0.95 else "Slight drop-off"}


def build_profile(name, fights_all, stats, tott_rows, event_date, grec=None):
    n = norm(name)
    fs = sorted(fights_all.get(n, []), key=lambda f: f["date"] or dt.date.min, reverse=True)
    t = tott_rows[0] if tott_rows else None
    p = {"name": name, "found": bool(fs), "ufc_fights": len(fs)}
    dob = parse_date(t["DOB"], "%b %d, %Y") if t else None
    reach = re.search(r"(\d+)", t["REACH"]) if t else None
    p["tape"] = {"height": (t["HEIGHT"] if t and t["HEIGHT"] not in ("--", "") else None),
                 "reach": int(reach.group(1)) if reach else None,
                 "stance": (t["STANCE"] or None) if t else None,
                 "dob": dob.isoformat() if dob else None,
                 "age": round((event_date - dob).days / 365.25, 1) if (dob and event_date) else None}
    if not fs:
        return p
    wins = [f for f in fs if f["res"] == "W"]
    losses = [f for f in fs if f["res"] == "L"]
    draws = [f for f in fs if f["res"] == "D"]
    p["record"] = {"w": len(wins), "l": len(losses), "d": len(draws), "nc": len(fs) - len(wins) - len(losses) - len(draws)}
    fin = {}
    for kind in ("KO", "SUB", "DEC"):
        fin["wins_" + kind.lower()] = sum(1 for f in wins if f["method"] == kind)
        fin["loss_" + kind.lower()] = sum(1 for f in losses if f["method"] == kind)
    fin["wins_other"] = len(wins) - fin["wins_ko"] - fin["wins_sub"] - fin["wins_dec"]
    fin["loss_other"] = len(losses) - fin["loss_ko"] - fin["loss_sub"] - fin["loss_dec"]
    fin["dec_rate"] = pct(sum(1 for f in fs if f["method"] == "DEC"), len(fs))
    fin["finish_rate"] = pct(fin["wins_ko"] + fin["wins_sub"], len(wins))
    fr = [int(f["round"]) for f in wins if f["method"] in ("KO", "SUB") and f["round"].isdigit()]
    fin["avg_finish_round"] = round(sum(fr) / len(fr), 1) if fr else None
    p["finish"] = fin
    r, sf = rates_for(fs, stats)
    p["stat_fights"] = sf
    if r:
        p["rates"] = r
    stat_fs = [f for f in fs if (f["event"], f["bout"]) in stats and f["mins"]]
    rr, rsf = rates_for(stat_fs[:3], stats)
    if rr and rsf >= 2 and sf > rsf:
        p["rates_recent"] = rr
        p["recent_n"] = rsf
    wcs = [f["wc"] for f in fs if f["wc"]]
    female = bool(wcs) and sum(1 for c in wcs if c.startswith("Women's")) * 2 > len(wcs)
    p["female"] = female
    for f in fs:
        f["wc"] = canon_wc(f["wc"], female) if f["wc"] else f["wc"]
    recent_wc = [f["wc"] for f in fs[:5] if f["wc"] and f["wc"] not in ("Catch Weight", "Open Weight")]
    normal = None
    if recent_wc:
        cnt = Counter(recent_wc)
        top = max(cnt.values())
        normal = next(c for c in recent_wc if cnt[c] == top)
    p["weight"] = {"normal": normal, "history": dict(Counter(f["wc"] for f in fs if f["wc"])), "last": fs[0]["wc"]}
    p["form"] = [{"res": f["res"], "opp": f["opp"], "method": f["method_raw"].strip(), "round": f["round"],
                  "date": f["date"].isoformat() if f["date"] else None, "wc": f["wc"], "title": f["title"],
                  "event": f["event"]} for f in fs[:5]]
    p["last_fight_date"] = fs[0]["date"].isoformat() if fs[0]["date"] else None
    p["sos"] = sos_for(fs, grec) if grec else None
    p["durability"] = durability_for(fs, r)
    p["cardio"] = cardio_for(fs, stats)
    p["style"] = style(p)
    return p


def head_to_head(red, blue, fights):
    """Prior meetings between the two, and opponents both have faced (most recent fight against each)."""
    rn, bn = norm(red), norm(blue)
    key = lambda f: f["date"] or dt.date.min
    rf = sorted(fights.get(rn, []), key=key, reverse=True)
    bf = sorted(fights.get(bn, []), key=key, reverse=True)
    prior = [{"res": f["res"], "method": f["method_raw"], "round": f["round"], "date": f["date"].isoformat() if f["date"] else None,
              "event": f["event"]} for f in rf if norm(f["opp"]) == bn]
    ro, bo = {}, {}
    for f in rf:
        ro.setdefault(norm(f["opp"]), f)
    for f in bf:
        bo.setdefault(norm(f["opp"]), f)
    common = []
    for k in ro:
        if k in bo and k not in (rn, bn):
            a, b = ro[k], bo[k]
            fmt = lambda f: {"res": f["res"], "method": f["method_raw"], "round": f["round"], "date": f["date"].isoformat() if f["date"] else None}
            common.append({"opp": a["opp"], "red": fmt(a), "blue": fmt(b)})
    return {"prior": prior, "common": common[:6]}


# ----------------------------------------------------------------- style
def style(p):
    r, fin = p.get("rates"), p["finish"]
    wins = p["record"]["w"]
    tags = []
    if not r:
        label = "Not enough stat history"
        grap = None
    else:
        grap = (min(r["td15"] / 3, 1) * 0.4 + min(r["ctrl"] / 0.30, 1) * 0.4 + min(r["sub15"] / 1.5, 1) * 0.2)
        if grap >= 0.55:
            label = "Grappler"
        elif grap >= 0.30:
            label = "Mixed: striking with wrestling"
        else:
            label = "Striker"
        if label == "Striker":
            if r["slpm"] >= 5.0:
                tags.append("Volume striker")
            if r["kd_pf"] >= 0.5 or (wins and fin["wins_ko"] / wins >= 0.5):
                tags.append("Power")
            if r["sapm"] <= 2.6 and (r["def"] or 0) >= 0.58:
                tags.append("Hard to hit")
        if r["sub15"] >= 1.0:
            tags.append("Submission threat")
        if r["ctrl"] >= 0.2:
            tags.append("Heavy control")
    if wins >= 3:
        fr = fin["finish_rate"] or 0
        if fr >= 0.7:
            tags.append("Finisher")
        elif fin["dec_rate"] is not None and fin["dec_rate"] >= 0.55:
            tags.append("Goes to decision")
    if p["ufc_fights"] >= 4 and (fin["loss_ko"] >= 2 or (r and r["kd_abs_pf"] >= 0.6)):
        tags.append("Chin concerns")
    return {"label": label, "tags": tags, "grap": round(grap, 2) if grap is not None else None,
            "text": synopsis(p, label)}


def f1(x, d=1):
    return "n/a" if x is None else ("%." + str(d) + "f") % x


def pc(x):
    return "n/a" if x is None else "%d%%" % round(x * 100)


def synopsis(p, label):
    name = p["name"].split()[-1] if " " in p["name"] else p["name"]
    P = pron(p.get("female"))
    r, fin, rec = p.get("rates"), p["finish"], p["record"]
    s = []
    if r:
        if label == "Striker":
            s.append("%s is a striker first: %s of %s significant strikes land at range, and %s throws %s per minute at %s accuracy while "
                     "absorbing %s." % (name, pc(r["dist"]), P["his"], P["he"], f1(r["slpm"]), pc(r["acc"]), f1(r["sapm"])))
        elif label == "Grappler":
            s.append("%s is grappling-heavy: %s takedowns per 15 minutes, %s of fight time spent in control and %s submission "
                     "attempts per 15." % (name, f1(r["td15"]), pc(r["ctrl"]), f1(r["sub15"])))
        else:
            s.append("%s mixes the two: %s sig. strikes a minute at %s accuracy, with %s takedowns per 15 minutes and %s of the "
                     "clock in control." % (name, f1(r["slpm"]), pc(r["acc"]), f1(r["td15"]), pc(r["ctrl"])))
        if r["tddef"] is not None and r["def"] is not None:
            s.append("Defensively %s stops %s of takedowns and avoids %s of strikes." % (P["he"], pc(r["tddef"]), pc(r["def"])))
    wins = rec["w"]
    if wins:
        bits = []
        if fin["wins_ko"]:
            bits.append("%d by KO/TKO" % fin["wins_ko"])
        if fin["wins_sub"]:
            bits.append("%d by submission" % fin["wins_sub"])
        if fin["wins_dec"]:
            bits.append("%d by decision" % fin["wins_dec"])
        ending = "Of %d UFC wins, %s." % (wins, ", ".join(bits))
        if fin["avg_finish_round"]:
            ending += " %s finishes arrive in round %s on average." % (P["His"], f1(fin["avg_finish_round"]))
        s.append(ending)
    if fin["dec_rate"] is not None:
        s.append("%s of %s UFC fights have gone the distance." % (pc(fin["dec_rate"]), P["his"]))
    lo = []
    if fin["loss_ko"]:
        lo.append("knocked out %d time%s" % (fin["loss_ko"], "" if fin["loss_ko"] == 1 else "s"))
    if fin["loss_sub"]:
        lo.append("submitted %d time%s" % (fin["loss_sub"], "" if fin["loss_sub"] == 1 else "s"))
    if lo:
        s.append("%s has been " % P["He"] + " and ".join(lo) + ".")
    if p["ufc_fights"] < 4:
        s.append("Only %d UFC fight%s on file, so treat these numbers as a small sample." % (p["ufc_fights"], "" if p["ufc_fights"] == 1 else "s"))
    return " ".join(s)


# ----------------------------------------------------------------- weight class note
def weight_note(p, upcoming_wc_raw):
    """Plain-language note on whether this bout is outside the fighter's normal weight class.
    Compares divisions by their base name plus gender, so a women's bout listed as plain 'Strawweight' is not flagged."""
    P = pron(p.get("female") or is_female_wc(upcoming_wc_raw))
    female = p.get("female") or is_female_wc(upcoming_wc_raw)
    up = canon_wc(wc_norm(upcoming_wc_raw), female) if wc_norm(upcoming_wc_raw) else None
    w = p.get("weight") or {}
    normal = canon_wc(w.get("normal"), female) if w.get("normal") else None
    if upcoming_wc_raw and re.search(r"catch ?weight", upcoming_wc_raw, re.I):
        return {"outside": True, "level": "warn", "text": "Catchweight bout (%s). This is not a standard division, so both fighters are off their usual limit." % upcoming_wc_raw.strip()}
    if not up or not normal:
        return {"outside": False, "level": "info", "text": "No weight-class history on file." if not normal else "Fighting at %s." % (up or "an unlisted weight")}
    hist = {}
    for k, v in (w.get("history") or {}).items():
        ck = canon_wc(k, female)
        hist[ck] = hist.get(ck, 0) + v
    if up == normal:
        n = hist.get(up, 0)
        return {"outside": False, "level": "ok", "text": "Normal weight class: %s (%d of %d UFC fights here)." % (up, n, sum(hist.values()))}
    a, b = ORDER.get(wc_base(up)), ORDER.get(wc_base(normal))
    direction = ""
    if a and b and a != b:
        direction = "moving up" if a > b else "dropping down"
    been = hist.get(up, 0)
    hist_note = "%s has fought at %s %d time%s before." % (P["He"], up, been, "" if been == 1 else "s") if been else "First UFC fight at %s." % up
    return {"outside": True, "level": "warn",
            "text": "OUTSIDE %s NORMAL WEIGHT CLASS: usually %s, this bout is at %s%s. %s" % (
                P["his"].upper(), normal, up, " (" + direction + ")" if direction else "", hist_note)}


# ----------------------------------------------------------------- matchup keys
def matchup(red, blue, event_date=None):
    keys = []
    rn, bn = red["name"].split()[-1], blue["name"].split()[-1]
    rr, br = red.get("rates"), blue.get("rates")
    if rr and br:
        rs, bs = red["style"]["label"], blue["style"]["label"]
        if rs != bs:
            keys.append(("Style clash", "%s is classed as %s and %s as %s, so the fight turns on who dictates where it happens." % (
                rn, rs.lower(), bn, bs.lower())))
        else:
            keys.append(("Style", "Both fighters are classed as %s; expect the difference to come from output and defense." % rs.lower()))
        for atk, dfn, an, dn in ((rr, br, rn, bn), (br, rr, bn, rn)):
            if atk["td15"] >= 1.5 and dfn["tddef"] is not None and dfn["tddef"] < 0.65:
                keys.append(("Takedown edge: " + an, "%s lands %s takedowns per 15 minutes and %s stops only %s of them." % (an, f1(atk["td15"]), dn, pc(dfn["tddef"]))))
            elif atk["td15"] >= 1.5 and dfn["tddef"] is not None and dfn["tddef"] >= 0.80:
                keys.append(("Takedowns neutralized: " + an, "%s wants takedowns (%s per 15) but %s stops %s of them." % (an, f1(atk["td15"]), dn, pc(dfn["tddef"]))))
        for atk, dfn, an, dn in ((rr, br, rn, bn), (br, rr, bn, rn)):
            if atk["slpm"] >= 4.5 and dfn["def"] is not None and dfn["def"] < 0.52:
                keys.append(("Striking edge: " + an, "%s throws %s per minute and %s avoids only %s of strikes." % (an, f1(atk["slpm"]), dn, pc(dfn["def"]))))
    for a, b, an, bn_ in ((red, blue, rn, bn), (blue, red, bn, rn)):
        fa, fb = a.get("finish"), b.get("finish")
        if fa and fb and (fa["finish_rate"] or 0) >= 0.7 and a["record"]["w"] >= 4 and fb["loss_ko"] + fb["loss_sub"] >= 2:
            keys.append(("Finish risk for " + bn_, "%s finishes %s of %s wins and %s has lost by stoppage %d times." % (an, pc(fa["finish_rate"]), pron(a.get("female"))["his"], bn_, fb["loss_ko"] + fb["loss_sub"])))
    fr, fb = red.get("finish"), blue.get("finish")
    if fr and fb and (fr["dec_rate"] or 0) >= 0.5 and (fb["dec_rate"] or 0) >= 0.5:
        keys.append(("Decision lean", "Over half of both fighters' UFC fights have gone the distance (%s and %s)." % (pc(fr["dec_rate"]), pc(fb["dec_rate"]))))
    tr, tb = red["tape"], blue["tape"]
    if tr.get("reach") and tb.get("reach") and abs(tr["reach"] - tb["reach"]) >= 3:
        longer, shorter = (rn, bn) if tr["reach"] > tb["reach"] else (bn, rn)
        keys.append(("Reach", "%s has a %d-inch reach advantage over %s." % (longer, abs(tr["reach"] - tb["reach"]), shorter)))
    if tr.get("age") and tb.get("age") and abs(tr["age"] - tb["age"]) >= 4:
        young, old = (rn, bn) if tr["age"] < tb["age"] else (bn, rn)
        keys.append(("Age", "%s is %s years younger than %s." % (young, f1(abs(tr["age"] - tb["age"])), old)))
    for p, nm in ((red, rn), (blue, bn)):
        lf = p.get("last_fight_date")
        if lf and event_date:
            days = (event_date - dt.date.fromisoformat(lf)).days
            if days >= 300:
                keys.append(("Layoff: " + nm, "%s is coming off %d days without a fight." % (nm, days)))
            elif days <= 49:
                keys.append(("Quick turnaround: " + nm, "%s fought %d days before this event." % (nm, days)))
    return keys


# ----------------------------------------------------------------- main
def main():
    card = load_json(DATA / "card.json")
    if not card:
        sys.exit("data/card.json is missing: run scripts/fetch_card.py first")
    names = []
    for b in card["bouts"]:
        names += [b["red"]["name"], b["blue"]["name"]]
    wanted = {norm(n) for n in names}
    event_date = dt.date.fromisoformat(card["event"]["date"])
    print("loading UFCStats mirror...")
    ev_dates, fights, stats, tott, grec = load_tables(wanted)
    out = {}
    for n in names:
        out[n] = build_profile(n, fights, stats, tott.get(norm(n)), event_date, grec)
        print("  %-24s found=%s ufc_fights=%s" % (n, out[n]["found"], out[n]["ufc_fights"]))
    extra = {b["id"]: head_to_head(b["red"]["name"], b["blue"]["name"], fights) for b in card["bouts"]}
    built = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    save_json(DATA / "fighters.json", {"built": built, "fighters": out})
    for b in card["bouts"]:
        extra[b["id"]]["female"] = is_female_bout(b, out.get(b["red"]["name"]), out.get(b["blue"]["name"]))
    save_json(DATA / "bouts_extra.json", extra)


if __name__ == "__main__":
    main()
