#!/usr/bin/env python3
"""Make fictional demo data so the site can be built and looked at with no network.
Fighter profiles go through the real build_profile() / head_to_head() code from synthetic fight rows.
Everything here is invented: names, records, numbers, headlines, books, line moves, past results."""
import datetime as dt
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fighters as F  # noqa: E402
from common import DATA, iso, load_json, ml_to_prob, norm, now_utc, parse_iso, prob_to_ml, save_json  # noqa: E402

random.seed(7)
# name -> (style, normal weight class, fades late?, age birth-year, opponent strength 'light'/'tough'/None, fights)
D, S, K = "Decision - Unanimous", "Submission", "KO/TKO"
SPEC = {
    "Kenji Alvarado": ("strike", "Featherweight", True, 1999, "light", [("Ivo Brandt", "W", D, 3, "5:00"), ("Cass Raine", "W", K, 1, "2:11"), ("Ty Moreau", "W", S, 2, "3:40"), ("Dax Orlov", "W", K, 2, "1:05"), ("Lee Hart", "L", "Decision - Split", 3, "5:00"), ("Pete Calder", "W", D, 3, "5:00"), ("Sam Okoro", "W", K, 1, "0:48")]),
    "Mattias Droog": ("grap", "Lightweight", False, 1990, "tough", [("Pete Calder", "W", D, 3, "5:00"), ("Joel Marsh", "L", D, 3, "5:00"), ("Ty Moreau", "L", S, 2, "4:10"), ("Neil Ibarra", "W", S, 3, "2:30"), ("Rob Venn", "W", D, 3, "5:00"), ("Al Kessler", "W", S, 1, "4:02")]),
    "Ivo Brandt": ("strike", "Featherweight", False, 1996, None, [("Cass Raine", "W", "Decision - Split", 3, "5:00"), ("A. One", "W", K, 1, "1:30"), ("B. Two", "W", K, 2, "2:00"), ("C. Three", "L", K, 1, "3:10"), ("D. Four", "W", D, 3, "5:00"), ("E. Five", "L", K, 2, "0:55")]),
    "Cass Raine": ("mixed", "Featherweight", False, 1995, None, [("Ivo Brandt", "L", "Decision - Split", 3, "5:00"), ("G. Seven", "L", S, 2, "4:00"), ("H. Eight", "W", D, 3, "5:00"), ("F. Six", "W", "Decision - Split", 3, "5:00")]),
    "Ty Moreau": ("grap", "Welterweight", False, 1997, None, [("Mattias Droog", "W", S, 2, "4:10"), ("I. Nine", "W", S, 1, "2:45"), ("J. Ten", "W", S, 2, "1:20"), ("K. Eleven", "W", D, 3, "5:00"), ("L. Twelve", "W", K, 3, "0:30")]),
    "Pete Calder": ("strike", "Welterweight", False, 1991, None, [("M. Thirteen", "W", D, 3, "5:00"), ("N. Fourteen", "L", D, 3, "5:00"), ("O. Fifteen", "L", K, 2, "2:02"), ("P. Sixteen", "W", "Decision - Split", 3, "5:00"), ("Q. Seventeen", "W", D, 3, "5:00")]),
}
ODD_WC = {"Kenji Alvarado": ["Featherweight"] * 6 + ["Lightweight"]}  # the sample bout is at Lightweight, normally Featherweight


def round_rows(kind, rnd, tm, won, fade):
    """Synthetic round-by-round stat rows (one per round) for a fighter and his opponent."""
    mine, theirs = [], []
    for r in range(1, rnd + 1):
        dur = 5.0 if r < rnd else max(F.secs(tm) / 60.0, 0.3)
        f = 1.0 if r == 1 else (fade ** (r - 1))

        def row(spm, acc, tdl, tda, sub, ctrl_share, kd, dist, clin):
            sig = max(int(dur * spm * f), 1)
            att = int(sig / acc)
            return {"ROUND": "Round %d" % r, "KD": str(kd), "SIG.STR.": "%d of %d" % (sig, att), "TOTAL STR.": "%d of %d" % (sig + 3, att + 6),
                    "TD": "%d of %d" % (tdl, tda), "SUB.ATT": str(sub), "CTRL": "%d:%02d" % divmod(int(dur * 60 * ctrl_share), 60),
                    "HEAD": "%d of %d" % (int(sig * .6), int(att * .6)), "BODY": "%d of %d" % (int(sig * .2), int(att * .2)),
                    "LEG": "%d of %d" % (sig - int(sig * .6) - int(sig * .2), att - int(att * .6) - int(att * .2)),
                    "DISTANCE": "%d of %d" % (int(sig * dist), int(att * dist)), "CLINCH": "%d of %d" % (int(sig * clin), int(att * clin)),
                    "GROUND": "%d of %d" % (sig - int(sig * dist) - int(sig * clin), att - int(att * dist) - int(att * clin))}
        if kind == "strike":
            mine.append(row(5.2, .5, 0, 1, 0, .03, 1 if (won and r == rnd) else 0, .85, .1))
            theirs.append(row(2.6, .45, 1 if r == 2 else 0, 1, 0, .1, 0, .7, .15))
        elif kind == "grap":
            mine.append(row(2.8, .46, 1, 2, 1 if r % 2 else 0, .36, 0, .5, .2))
            theirs.append(row(2.2, .42, 0, 1, 0, .05, 0, .7, .15))
        else:
            mine.append(row(3.9, .48, 0, 1, 0, .12, 0, .7, .15))
            theirs.append(row(3.2, .44, 0, 1, 0, .06, 0, .7, .15))
    return mine, theirs


def main():
    card = load_json(DATA / "card.json")
    today = dt.date.today()
    fights, stats, tott, grec = {}, {}, {}, {}
    for name, (kind, wc, fade_late, byear, opp_str, fl) in SPEC.items():
        lst = []
        for i, (opp, res, meth, rnd, tm) in enumerate(fl):
            date = today - dt.timedelta(days=75 + 110 * i)
            ev = "DEMO %s %d" % (name.split()[-1], i)
            bout = "%s vs. %s" % (name, opp)
            mins = F.minutes("3 Rnd (5-5-5)", rnd, tm)
            wcs = ODD_WC.get(name)
            w = wcs[min(i, len(wcs) - 1)] if wcs else wc
            lst.append({"event": ev, "date": date, "bout": bout, "me": name, "opp": opp, "res": res, "method": F.method_kind(meth),
                        "method_raw": meth, "round": str(rnd), "time": tm, "mins": mins, "wc": w, "title": False})
            me, op = round_rows(kind, rnd, tm, res == "W", .62 if fade_late else 1.0)
            stats[(ev, bout)] = {norm(name): me, norm(opp): op}
            w_, l_ = {"light": (3, 7), "tough": (11, 3)}.get(opp_str, (random.randint(5, 9), random.randint(3, 6)))
            grec.setdefault(norm(opp), {"w": w_ + (1 if res == "L" else 0), "l": l_ + (1 if res == "W" else 0), "d": 0})
        fights[norm(name)] = lst
        tott[norm(name)] = [{"FIGHTER": name, "HEIGHT": "5' 10\"", "REACH": "%d\"" % random.randint(68, 75), "STANCE": random.choice(["Orthodox", "Southpaw"]),
                             "DOB": "Mar %d, %d" % (random.randint(2, 25), byear)}]
    ev_date = dt.date.fromisoformat(card["event"]["date"])
    profs = {n: F.build_profile(n, fights, stats, tott[norm(n)], ev_date, grec) for n in SPEC}
    built = iso(now_utc())
    save_json(DATA / "fighters.json", {"built": built, "fighters": profs})
    save_json(DATA / "bouts_extra.json", {b["id"]: F.head_to_head(b["red"]["name"], b["blue"]["name"], fights) for b in card["bouts"]})

    # news (invented), including headlines that trip the keyword flags
    def nw(n, title, days):
        return {"title": "DEMO: " + title, "source": "Demo Wire", "url": "#", "date": (today - dt.timedelta(days=days)).isoformat()}
    news = {n: [nw(n, "%s says camp has gone well ahead of fight week" % n.split()[-1], 2)] for n in SPEC}
    news["Kenji Alvarado"].insert(0, nw("", "Alvarado steps in on short notice to replace injured opponent", 4))
    news["Ivo Brandt"].insert(0, nw("", "Brandt misses weight by 1.5 pounds on first attempt", 1))
    news["Pete Calder"] = []
    save_json(DATA / "news.json", news)

    # line history: 7 days up to now, irregular moves, one sharp jump, last point = now
    start = parse_iso(card["event"]["start"])
    t0 = start - dt.timedelta(days=7)
    hist = {"bouts": {}, "event_start": card["event"]["start"], "updated": iso(now_utc()), "checked": len(card["bouts"])}
    books = {"updated": iso(now_utc()), "bouts": {}}
    for bi, b in enumerate(card["bouts"]):
        ml = random.choice([-150, -125, -180, 110])
        pts, t = [], t0 + dt.timedelta(minutes=random.randint(0, 600))

        def other(r):
            pb = max(min(1.05 - ml_to_prob(r), .97), .03)
            return prob_to_ml(pb)
        n = 0
        while t < now_utc():
            pts.append([iso(t), ml, other(ml), "Demo"])
            n += 1
            step = random.choice([-15, -10, -5, 5, 10, 20])
            gap = random.randint(40, 900)
            if n == 4:
                step, gap = 38, 22  # a sharp move
            ml += step
            if -100 < ml < 100:
                ml = 105 if step > 0 else -105
            t += dt.timedelta(minutes=gap)
        pts.append([iso(now_utc() - dt.timedelta(minutes=7)), ml, other(ml), "Demo"])
        hist["bouts"][b["id"]] = {"red": b["red"]["name"], "blue": b["blue"]["name"], "points": pts}
        cur = pts[-1]
        bk = {}
        for j, nm in enumerate(["Demo Book A", "Demo Book B", "Demo Book C", "Demo Book D", "Demo Book E"]):
            d = random.choice([-10, -5, 0, 0, 5, 10])
            r_ = cur[1] + d
            if -100 < r_ < 100:
                r_ = cur[1]
            bk[nm] = [r_, other(r_) + random.choice([-5, 0, 0, 5])]
        books["bouts"][b["id"]] = {"t": cur[0], "books": bk}
    save_json(DATA / "history.json", hist)
    save_json(DATA / "books.json", books)

    # a past card for the archive page (fictional, results invented)
    past = today - dt.timedelta(days=16)
    ps = (now_utc() - dt.timedelta(days=16)).replace(hour=2, minute=0, second=0, microsecond=0)
    pb = [("Rex Dalton", "Omar Vega", "Lightweight", -140, 120, -190, 160, "Rex Dalton", "KO/TKO", "2", "3:41"),
          ("Hugo Lind", "Abe Castile", "Welterweight", 135, -155, 120, -140, "Abe Castile", "Decision - Unanimous", "3", "5:00"),
          ("Nico Parr", "Jay Thorne", "Bantamweight", -110, -110, 105, -125, "Nico Parr", "Submission", "1", "2:10")]
    arch = {"built": built, "events": [{"name": "DEMO FIGHT NIGHT 0 (fictional)", "date": past.isoformat(), "venue": "Demo Arena", "start": iso(ps), "bouts": []}]}
    for r, bl, wc, o1, o2, c1, c2, win, meth, rd, tm in pb:
        pts = [[iso(ps - dt.timedelta(days=7 - k)), o1 + (c1 - o1) * k // 6] for k in range(0, 7)]
        arch["events"][0]["bouts"].append({"id": "%s-vs-%s" % (r.split()[-1].lower(), bl.split()[-1].lower()), "red": r, "blue": bl, "weight_class": wc,
                                           "open": [o1, o2], "close": [c1, c2], "changes": 6, "points": pts,
                                           "result": {"winner": win, "method": meth, "round": rd, "time": tm}})
    save_json(DATA / "archive.json", arch)
    save_json(DATA / "events.json", {"events": {}})

    # hand-entered extras (what manual.json looks like)
    first = card["bouts"][0]["id"]
    save_json(DATA / "manual_demo.json", {"bouts": {first: {
        "weigh_in": {"red": "155.0", "blue": "155.5", "result": "made", "note": "Both made weight (demo)."},
        "method_odds": {"red_ko": "+320", "red_sub": "+900", "red_dec": "+160", "blue_ko": "+450", "blue_sub": "+600", "blue_dec": "+210"},
        "round_odds": {"over": "-135", "under": "+105", "line": "2.5"}}}})
    print("demo data written")


if __name__ == "__main__":
    main()
