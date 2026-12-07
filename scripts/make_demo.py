#!/usr/bin/env python3
"""Make fictional demo data (data/demo_out) so the site can be built and looked at with no network.
Fighter profiles go through the real build_profile() code from synthetic fight rows.
Everything here is invented: names, records, numbers, headlines, line moves."""
import datetime as dt
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fighters as F  # noqa: E402
from common import DATA, iso, load_json, norm, now_utc, parse_iso, save_json  # noqa: E402

random.seed(7)
# name -> (style seed, normal wc, list of (opp, res, method_raw, round, time))
SPEC = {
    "Kenji Alvarado": ("strike", "Featherweight", [("Ivo Brandt", "W", "Decision - Unanimous", 3, "5:00"), ("Cass Raine", "W", "KO/TKO", 1, "2:11"), ("Ty Moreau", "W", "Submission", 2, "3:40"), ("Dax Orlov", "W", "KO/TKO", 2, "1:05"), ("Lee Hart", "L", "Decision - Split", 3, "5:00"), ("Sam Okoro", "W", "KO/TKO", 1, "0:48")]),
    "Mattias Droog": ("grap", "Lightweight", [("Pete Calder", "W", "Decision - Unanimous", 3, "5:00"), ("Joel Marsh", "L", "Decision - Unanimous", 3, "5:00"), ("Neil Ibarra", "W", "Submission", 3, "2:30"), ("Rob Venn", "W", "Decision - Unanimous", 3, "5:00"), ("Al Kessler", "W", "Submission", 1, "4:02")]),
    "Ivo Brandt": ("strike", "Featherweight", [("A. One", "W", "KO/TKO", 1, "1:30"), ("B. Two", "W", "KO/TKO", 2, "2:00"), ("C. Three", "L", "KO/TKO", 1, "3:10"), ("D. Four", "W", "Decision - Unanimous", 3, "5:00"), ("E. Five", "L", "KO/TKO", 2, "0:55")]),
    "Cass Raine": ("mixed", "Featherweight", [("F. Six", "W", "Decision - Split", 3, "5:00"), ("G. Seven", "L", "Submission", 2, "4:00"), ("H. Eight", "W", "Decision - Unanimous", 3, "5:00")]),
    "Ty Moreau": ("grap", "Welterweight", [("I. Nine", "W", "Submission", 1, "2:45"), ("J. Ten", "W", "Submission", 2, "1:20"), ("K. Eleven", "W", "Decision - Unanimous", 3, "5:00"), ("L. Twelve", "W", "KO/TKO", 3, "0:30")]),
    "Pete Calder": ("strike", "Welterweight", [("M. Thirteen", "W", "Decision - Unanimous", 3, "5:00"), ("N. Fourteen", "L", "Decision - Unanimous", 3, "5:00"), ("O. Fifteen", "L", "KO/TKO", 2, "2:02"), ("P. Sixteen", "W", "Decision - Split", 3, "5:00"), ("Q. Seventeen", "W", "Decision - Unanimous", 3, "5:00")]),
}
ODD_WC = {"Kenji Alvarado": ["Featherweight"] * 5 + ["Lightweight"]}  # sample: bout is at Lightweight, normally Featherweight


def stat_rows(kind, mins, won):
    """One synthetic round-by-round row each for me and opp (whole-fight totals in one row)."""
    def row(sig_l, sig_a, td_l, td_a, sub, ctrl, kd, dist, clin, grd):
        return {"KD": str(kd), "SIG.STR.": "%d of %d" % (sig_l, sig_a), "TOTAL STR.": "%d of %d" % (sig_l + 5, sig_a + 8),
                "TD": "%d of %d" % (td_l, td_a), "SUB.ATT": str(sub), "CTRL": "%d:%02d" % divmod(ctrl, 60),
                "HEAD": "%d of %d" % (int(sig_l * .6), int(sig_a * .6)), "BODY": "%d of %d" % (int(sig_l * .2), int(sig_a * .2)),
                "LEG": "%d of %d" % (sig_l - int(sig_l * .6) - int(sig_l * .2), sig_a - int(sig_a * .6) - int(sig_a * .2)),
                "DISTANCE": "%d of %d" % (dist, sig_a), "CLINCH": "%d of %d" % (clin, sig_a), "GROUND": "%d of %d" % (grd, sig_a)}
    if kind == "strike":
        sig = int(mins * 5.2); me = row(sig, int(sig * 1.9), 0, 2, 0, 15, 1 if won else 0, int(sig * .85), int(sig * .1), sig - int(sig * .85) - int(sig * .1))
        op = row(int(mins * 2.6), int(mins * 5.2), 1, 3, 0, 40, 0, int(mins * 2), int(mins * .3), int(mins * .3))
    elif kind == "grap":
        sig = int(mins * 2.8); me = row(sig, int(sig * 2), 3, 6, 2, int(mins * 60 * .38), 0, int(sig * .5), int(sig * .2), sig - int(sig * .5) - int(sig * .2))
        op = row(int(mins * 2.2), int(mins * 4.4), 0, 2, 0, 20, 0, int(mins * 1.5), int(mins * .3), int(mins * .4))
    else:
        sig = int(mins * 3.9); me = row(sig, int(sig * 2), 1, 3, 0, int(mins * 60 * .15), 0, int(sig * .7), int(sig * .15), sig - int(sig * .7) - int(sig * .15))
        op = row(int(mins * 3.2), int(mins * 6), 0, 2, 0, 20, 0, int(mins * 2.4), int(mins * .4), int(mins * .4))
    return me, op


def main():
    card = load_json(DATA / "card.json")
    today = dt.date.today()
    fights, stats, tott = {}, {}, {}
    for name, (kind, wc, fl) in SPEC.items():
        lst = []
        for i, (opp, res, meth, rnd, tm) in enumerate(fl):
            date = today - dt.timedelta(days=75 + 110 * i)
            ev = "DEMO %s %d" % (name.split()[-1], i)
            bout = "%s vs. %s" % (name, opp)
            mins = F.minutes("3 Rnd (5-5-5)", rnd, tm)
            w = ODD_WC.get(name, [wc] * 9)[min(i, len(ODD_WC.get(name, [wc] * 9)) - 1)] if name in ODD_WC else wc
            lst.append({"event": ev, "date": date, "bout": bout, "me": name, "opp": opp, "res": res, "method": F.method_kind(meth),
                        "method_raw": meth, "round": str(rnd), "time": tm, "mins": mins, "wc": w, "title": False})
            me, op = stat_rows(kind, mins, res == "W")
            stats[(ev, bout)] = {norm(name): [me], norm(opp): [op]}
        fights[norm(name)] = lst
        tott[norm(name)] = [{"FIGHTER": name, "HEIGHT": "5' 10\"", "REACH": "%d\"" % random.randint(68, 75), "STANCE": random.choice(["Orthodox", "Southpaw"]),
                             "DOB": "%s %d, %d" % (random.choice(["Mar", "Aug", "Nov"]), random.randint(2, 25), random.randint(1991, 1998))}]
    ev_date = dt.date.fromisoformat(card["event"]["date"])
    profs = {n: F.build_profile(n, fights, stats, tott[norm(n)], ev_date) for n in SPEC}
    save_json(DATA / "fighters.json", {"built": iso(now_utc()), "fighters": profs})

    # news (invented)
    news = {n: [{"title": "DEMO: %s says camp has gone well ahead of fight week" % n.split()[-1], "source": "Demo Wire", "url": "#", "date": (today - dt.timedelta(days=2)).isoformat()},
                {"title": "DEMO: %s weigh-in plans and travel update" % n.split()[-1], "source": "Demo MMA", "url": "#", "date": (today - dt.timedelta(days=1)).isoformat()}] for n in SPEC}
    news["Pete Calder"] = []
    save_json(DATA / "news.json", news)

    # line history: a 7-day window ending now, irregular moves, last dot = now
    start = parse_iso(card["event"]["start"])
    t0 = start - dt.timedelta(days=7)
    hist = {"bouts": {}, "event_start": card["event"]["start"], "updated": iso(now_utc()), "checked": len(card["bouts"])}
    for b in card["bouts"]:
        ml = random.choice([-150, -125, -180, 110])
        pts, t = [], t0 + dt.timedelta(minutes=random.randint(0, 600))
        while t < now_utc():
            pts.append([iso(t), ml, (-ml if ml > 0 else -ml) and (100 + (abs(ml) - 100)) if False else (int(round(abs(ml) * .92)) if ml < 0 else -int(round(ml * 1.15))), "Demo"])
            step = random.choice([-15, -10, -5, 5, 10, 20])
            ml += step
            if -100 < ml < 100:
                ml = 105 if step > 0 else -105
            t += dt.timedelta(minutes=random.randint(40, 900))
        hist["bouts"][b["id"]] = {"red": b["red"]["name"], "blue": b["blue"]["name"], "points": pts}
    save_json(DATA / "history.json", hist)
    print("demo data written")


if __name__ == "__main__":
    main()
