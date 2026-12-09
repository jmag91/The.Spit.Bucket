#!/usr/bin/env python3
"""Build the static site into ./site from data/*.json.   python scripts/make_site.py

Pages: index.html (cover) > card.html (contents) > bout/<id>.html (one page per fight, with previous/next)
       picks.html (your saved picks and parlay builder) and archive.html (past cards).
"""
import datetime as dt
import html
import json
import math
import os
import shutil
import sys
import textwrap
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import assets as A  # noqa: E402
import fighters as F  # noqa: E402
import flags as FL  # noqa: E402
from common import DATA, ROOT, load_json, ml_to_prob, parse_iso, slug  # noqa: E402

SITE = ROOT / "site"
REPO = os.environ.get("GITHUB_REPOSITORY", "")
LIVE_BASE = ("https://raw.githubusercontent.com/%s/data/" % REPO) if REPO else ""
e = html.escape
PHOTO_EXT = ("jpg", "jpeg", "png", "webp")
GLOWS = [(255, 59, 46), (40, 150, 255), (40, 220, 120), (176, 96, 255), (255, 190, 40),
         (30, 220, 230), (255, 70, 170), (255, 122, 30), (170, 230, 40), (110, 120, 255)]


# ------------------------------------------------------------------ small helpers
def jdump(o):
    return json.dumps(o).replace("</", "<\\/")


def fmt_ml(v):
    return "n/a" if v is None else ("+%d" % v if v > 0 else "%d" % v)


def pc(x, d=0):
    return "n/a" if x is None else ("%." + str(d) + "f%%") % (x * 100)


def glow_vars(i):
    r, g, b = GLOWS[i % len(GLOWS)]
    lt = tuple(int(v + (255 - v) * .55) for v in (r, g, b))
    return "--c:%d,%d,%d;--cl:%d,%d,%d" % ((r, g, b) + lt)


def when_label(iso_s):
    return '<time datetime="%s" data-local>%s</time>' % (e(iso_s or ""), e((iso_s or "")[:16].replace("T", " ") + " UTC"))


TZ_JS = ("document.querySelectorAll('time[data-local]').forEach(function(t){var d=new Date(t.getAttribute('datetime'));"
         "if(!isNaN(d))t.textContent=d.toLocaleString([],{weekday:'short',month:'short',day:'numeric',hour:'numeric',minute:'2-digit',timeZoneName:'short'})});")


def install_block(root):
    return ('<div class="wrap" style="padding-top:0"><div class="install" id="install"><button class="btn" id="install-btn" type="button">Add The Spit Bucket to your phone</button>'
            '<span class="small">Opens like an app from your home screen.</span></div>'
            '<p class="foot">Fan-made stats and line tracking from free public sources, with no affiliation to any promotion or sportsbook. Lines can be delayed or wrong. '
            'Nothing here is betting advice or a prediction. Only bet what you can afford to lose; if gambling stops being fun, call 1-800-GAMBLER (US).</p></div>'
            '<dialog id="install-dlg"><h2 class="disp" style="margin-bottom:10px">Add to your home screen</h2><div id="install-msg"></div>'
            '<form method="dialog" style="margin-top:16px"><button class="btn">Got it</button></form></dialog>'
            '<script>var ROOT=%s;%s%s</script>' % (json.dumps(root), A.COMMON_JS, A.INSTALL_JS))


def topnav(root, active):
    def a(href, label, key):
        return '<a href="%s%s"%s>%s</a>' % (root, href, ' class="on"' if active == key else "", label)
    return ('<nav class="topnav">%s%s%s%s</nav>' % (
        a("index.html", "The Spit Bucket", "home"), a("card.html", "Contents", "card"), a("picks.html", "My picks", "picks"), a("archive.html", "Past cards", "archive")))


def page(title, body, root="", active="", nav=True, scripts=""):
    head = ('<link rel="manifest" href="%smanifest.webmanifest"><meta name="theme-color" content="#141413">'
            '<link rel="apple-touch-icon" href="%sapple-touch-icon.png"><link rel="icon" type="image/png" href="%sicon-192.png">'
            '<meta name="apple-mobile-web-app-capable" content="yes"><meta name="mobile-web-app-capable" content="yes">'
            '<meta name="apple-mobile-web-app-title" content="Spit Bucket"><meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">' % (root, root, root))
    inner = ('<div class="wrap page">%s%s</div>' % (topnav(root, active) if nav else "", body)) if nav else body
    return ('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
            '<title>%s</title>%s%s<style>%s</style></head><body>%s%s%s</body></html>' % (
                e(title), head, A.FONTS, A.CSS, inner, install_block(root), scripts))


# ------------------------------------------------------------------ cover
def cover(card):
    pts = " ".join("%.1f,%.1f" % (500 + 480 * math.cos(math.radians(22.5 + 45 * i)), 500 + 480 * math.sin(math.radians(22.5 + 45 * i))) for i in range(8))
    oct_svg = ('<svg class="oct" viewBox="0 0 1000 1000" aria-hidden="true"><polygon points="%s" fill="none" stroke="#ff5a4d" stroke-width="6"/>'
               '<polygon points="%s" fill="none" stroke="#ff5a4d" stroke-width="2" transform="translate(500 500) scale(.82) translate(-500 -500)"/></svg>' % (pts, pts))
    ev = card["event"] if card else None
    sub = ("%s &middot; %s" % (e(ev["name"]), e(ev["date"]))) if ev else "Fight card loading"
    body = ('<main class="cover">%s<div class="in"><div class="kick">Fight week briefing</div>'
            '<h1 class="title"><span>The Spit</span><span class="r">Bucket</span></h1><div class="rule"></div>'
            '<div class="kick" style="letter-spacing:.2em">%s</div>'
            '<a class="enter" href="card.html">Enter the Octagon</a>'
            '<p class="fine">Fan-made stats and line tracking. Not affiliated with or endorsed by any promotion. Not betting advice.</p></div></main>' % (oct_svg, sub))
    return page("The Spit Bucket", body, nav=False)


def event_header(ev):
    venue = ev.get("venue") or "Location to be announced"
    return ('<header class="evhead"><div class="evk">Up next</div><h1 class="evname blk">%s</h1><div class="evvenue blk">%s</div>'
            '<div class="evtime blk" id="sg-time" data-iso="%s">%s</div></header>' % (
                e((ev.get("name") or "Fight night").upper()), e(venue), e(ev["start"]), e(ev["start"][:16].replace("T", " ") + " UTC")))


EVENT_JS = ("(function(){var t=document.getElementById('sg-time'),d=new Date(t.getAttribute('data-iso'));if(!isNaN(d))t.textContent=d.toLocaleString([],"
            "{weekday:'short',month:'short',day:'numeric',hour:'numeric',minute:'2-digit',timeZoneName:'short'})})();")


# ------------------------------------------------------------------ contents page
def card_page(card, hist, demo, order):
    ev = card["event"]
    out = []
    if demo:
        out.append('<div class="alert warn"><b>DEMO DATA.</b> Fictional fighters, numbers and line moves, built to preview the layout.</div>')
    out.append(event_header(ev))
    out.append('<div class="banner" id="since" hidden></div>')
    if order:
        out.append('<div class="btnrow"><a class="btn red" href="bout/%s.html">Start with the main event &rsaquo;</a><a class="btn" href="picks.html">My picks</a><a class="btn" href="archive.html">Past cards</a></div>' % e(order[0]["id"]))
    segs = {}
    for b in card["bouts"]:
        segs.setdefault(b["segment"] or "Card", []).append(b)
    for seg, bs in segs.items():
        out.append('<div class="sec"><div class="sech"><h2>%s</h2><span class="small">%d fight%s</span></div><div class="stack" style="gap:26px;padding-bottom:12px">' % (e(seg), len(bs), "" if len(bs) == 1 else "s"))
        for b in bs:
            h = hist.get("bouts", {}).get(b["id"], {}).get("points", [])
            last = h[-1] if h else None
            line = ("%s / %s" % (fmt_ml(last[1]), fmt_ml(last[2]))) if last else "Line not tracked yet"
            avail = any(o["id"] == b["id"] for o in order)
            href = 'bout/%s.html' % e(b["id"]) if avail else "#"
            out.append(
                '<a class="panel bout" style="%s" href="%s"><div class="n blk">%s<div class="small" style="font-weight:400">%s</div></div>'
                '<div class="mid">%s &middot; %d rds<div style="font-size:16px;color:#fff;font-weight:700;margin-top:2px" id="ln-%s">%s</div><div id="ch-%s">%d line changes</div></div>'
                '<div class="n blk" style="text-align:right">%s<div class="small" style="font-weight:400">%s</div></div><div class="go">Open matchup &#8250;</div></a>' % (
                    glow_vars(b["order"] - 1), href, e(b["red"]["name"]), e(b["red"].get("record") or ""), e(wc_disp(b, FEM.get(b["id"], False))), b["rounds"],
                    e(b["id"]), e(line), e(b["id"]), max(len(h) - 1, 0), e(b["blue"]["name"]), e(b["blue"].get("record") or "")))
        out.append('</div></div>')
    cdata = {"bouts": [{"id": b["id"], "red": b["red"]["name"], "blue": b["blue"]["name"]} for b in card["bouts"]], "live": LIVE_BASE,
             "hist": {k: {"points": v.get("points", [])} for k, v in hist.get("bouts", {}).items()}}
    scripts = '<script id="cdata" type="application/json">%s</script><script>%s%s%s</script>' % (jdump(cdata), TZ_JS, EVENT_JS, "var ROOT='';" + A.COMMON_JS + A.CONTENTS_JS)
    return page("Contents · The Spit Bucket", "".join(out), active="card", scripts=scripts)


# ------------------------------------------------------------------ fighter panels
def photo_for(name):
    for ext in PHOTO_EXT:
        if (ROOT / "photos" / ("%s.%s" % (slug(name), ext))).exists():
            return "%s.%s" % (slug(name), ext)
    return None


def avatar(name, corner):
    f = photo_for(name)
    if f:
        return '<img class="avatar %s" src="../photos/%s" alt="%s" loading="lazy">' % (corner, e(f), e(name))
    ini = "".join(w[0] for w in name.split()[:2]).upper()
    col = "#ff5a4d" if corner == "red" else "#6aaeff"
    return ('<svg class="avatar %s" viewBox="0 0 84 84" role="img" aria-label="No photo for %s"><rect width="84" height="84" fill="#242422"/>'
            '<circle cx="42" cy="32" r="14" fill="#3c3c38"/><path d="M14 84 Q14 54 42 54 Q70 54 70 84Z" fill="#3c3c38"/>'
            '<text x="42" y="76" text-anchor="middle" font-size="13" font-weight="700" fill="%s">%s</text></svg>' % (corner, e(name), col, e(ini)))


def rows_html(rows):
    return "".join('<div class="row"><span>%s</span><b>%s</b></div>' % (e(a), e(str(b if b is not None else "n/a"))) for a, b in rows)


def side_html(p, corner, bout, news, note):
    col = "red" if corner == "red" else "blue"
    nm = p["name"]
    out = ['<section class="side">']
    rec = p.get("record")
    recs = ("%d-%d-%d UFC" % (rec["w"], rec["l"], rec["d"])) if rec else "No UFC fights on file"
    out.append('<div class="panel"><div class="hdr">%s<div style="min-width:0"><div class="tags"><span class="tag t-%s">%s corner</span></div>'
               '<div class="blk" style="font-size:25px;line-height:1.15;margin-top:6px">%s</div><div class="small">%s%s</div></div></div></div>' % (
                   avatar(nm, corner), col, corner.title(), e(nm), e(recs), (" &middot; listed " + e(bout[corner].get("record") or "")) if bout[corner].get("record") else ""))
    out.append('<div class="alert %s"><b>Weight class.</b> %s</div>' % (note["level"], e(note["text"])))
    t = p["tape"]
    out.append('<div class="panel"><h3>Tale of the tape</h3>%s</div>' % rows_html([("Age", t.get("age")), ("Height", t.get("height")), ("Reach", ('%s"' % t["reach"]) if t.get("reach") else None), ("Stance", t.get("stance"))]))
    if not p["found"]:
        out.append('<div class="panel"><h3>Fight history</h3><p class="small">No UFC fights found for this name in the stats source: a UFC debut, or a name spelled differently there. Style analysis is skipped rather than guessed.</p></div>')
    else:
        r, rr = p.get("rates"), p.get("rates_recent")
        if r:
            srows = [("Sig. strikes landed / min", F.f1(r["slpm"])), ("Striking accuracy", pc(r["acc"])), ("Sig. strikes absorbed / min", F.f1(r["sapm"])),
                     ("Striking defense", pc(r["def"])), ("Takedowns / 15 min", F.f1(r["td15"])), ("Takedown accuracy", pc(r["tdacc"])),
                     ("Takedown defense", pc(r["tddef"])), ("Submission attempts / 15", F.f1(r["sub15"])), ("Control time share", pc(r["ctrl"])),
                     ("Knockdowns / fight", F.f1(r["kd_pf"], 2))]
            out.append('<div class="panel"><h3>Career stats</h3>%s<div class="small" style="margin-top:8px">From %d UFC fights with round data. Source: UFCStats mirror.</div></div>' % (rows_html(srows), p["stat_fights"]))
        if r and rr:
            def arrow(a, b, higher_good=True, fmt=lambda x: F.f1(x)):
                if a is None or b is None:
                    return "n/a"
                d = b - a
                better = (d > 0) == higher_good
                mark = "&#9650;" if d > 0 else "&#9660;" if d < 0 else "&#8211;"
                color = "var(--mute)" if abs(d) < 1e-9 else ("var(--green)" if better else "var(--amber)")
                return '%s <span class="small">&rarr;</span> %s <span style="color:%s">%s</span>' % (fmt(a), fmt(b), color, mark)
            lines = [("Strikes landed / min", arrow(r["slpm"], rr["slpm"])), ("Striking accuracy", arrow(r["acc"], rr["acc"], True, pc)),
                     ("Striking defense", arrow(r["def"], rr["def"], True, pc)), ("Takedowns / 15", arrow(r["td15"], rr["td15"])), ("Control share", arrow(r["ctrl"], rr["ctrl"], True, pc))]
            out.append('<div class="panel"><h3>Last %d fights vs career</h3>%s<div class="small" style="margin-top:8px">Career figure &rarr; recent figure. Green means trending up, amber means trending down.</div></div>' % (
                p["recent_n"], "".join('<div class="row"><span>%s</span><b>%s</b></div>' % (e(a), b) for a, b in lines)))
        sig = []
        s = p.get("sos")
        if s:
            sig.append(("Schedule strength", "%s (opponents won %s)" % (s["label"], pc(s["avg_opp_win"]))))
            sig.append(("Wins over winning-record opponents", s["quality_wins"]))
        d = p.get("durability") or {}
        sig.append(("Knocked out in the UFC", "%d time%s" % (d.get("ko_losses", 0), "" if d.get("ko_losses", 0) == 1 else "s")))
        if d.get("last_ko_loss"):
            sig.append(("Most recent KO loss", d["last_ko_loss"]))
        if d.get("kd_abs_pf") is not None:
            sig.append(("Knockdowns absorbed / fight", F.f1(d["kd_abs_pf"], 2)))
        c = p.get("cardio")
        sig.append(("Output in rounds 3+ vs round 1", ("%s (%d%%, %d fights)" % (c["label"], round(c["ratio"] * 100), c["fights"])) if c else "Not enough 3-round fights"))
        out.append('<div class="panel"><h3>Durability, cardio, schedule</h3>%s<div class="small" style="margin-top:8px">Schedule strength uses opponents\' overall UFC records (less the bout against this fighter), so it is a rough guide.</div></div>' % rows_html(sig))
        fin = p["finish"]
        w, l = rec["w"], rec["l"]

        def seg_bar(vals):
            return '<div class="bar">%s</div>' % "".join('<div title="%s" style="flex:%d;background:%s"></div>' % (e(n_), v, c_) for (v, n_), c_ in zip(vals, ("#ff5a4d", "#b9a2ff", "#6aaeff")) if v)
        out.append('<div class="panel"><h3>How %s finishes</h3><div class="small" style="margin:6px 0">Wins (%d)</div>%s'
                   '<div class="small" style="margin:6px 0">KO/TKO %d &middot; Submission %d &middot; Decision %d%s</div>'
                   '<div class="small" style="margin:10px 0 6px">Losses (%d): KO/TKO %d &middot; Submission %d &middot; Decision %d</div>'
                   '<div class="row"><span>UFC fights that went the distance</span><b>%s</b></div>%s</div>' % (
                       F.pron(p.get("female"))["he"], w, seg_bar([(fin["wins_ko"], "KO/TKO"), (fin["wins_sub"], "Submission"), (fin["wins_dec"], "Decision")]),
                       fin["wins_ko"], fin["wins_sub"], fin["wins_dec"], (" &middot; Other %d" % fin["wins_other"]) if fin["wins_other"] else "",
                       l, fin["loss_ko"], fin["loss_sub"], fin["loss_dec"], pc(fin["dec_rate"]),
                       ('<div class="row"><span>Average finishing round</span><b>%s</b></div>' % F.f1(fin["avg_finish_round"])) if fin["avg_finish_round"] else ""))
        st = p["style"]
        tags = "".join('<span class="tag t-%s">%s</span>' % (("amber" if "Chin" in x else "green" if x in ("Finisher", "Power") else "blue"), e(x)) for x in st["tags"])
        out.append('<div class="panel"><h3>Fighting style</h3><div class="disp" style="font-size:26px;margin:6px 0">%s</div><div class="tags" style="margin-bottom:10px">%s</div>'
                   '<p style="margin:0;font-size:15px">%s</p><div class="small" style="margin-top:8px">Rule-based read of this fighter\'s UFC fights, not an opinion.</div></div>' % (e(st["label"]), tags, e(st["text"])))
        fm = []
        for f in p["form"]:
            cls = {"W": "t-green", "L": "t-red"}.get(f["res"], "")
            fm.append('<div><span class="res tag %s">%s</span><div style="font-weight:600;margin-top:4px">%s</div><div class="small">%s &middot; %s</div></div>' % (
                cls, e(f["res"]), e(f["opp"]), e(f["method"].replace("Decision - ", "Dec ")), e((f["date"] or "")[:7])))
        out.append('<div class="panel"><h3>Last %d fights</h3><div class="form" style="margin-top:8px">%s</div></div>' % (len(p["form"]), "".join(fm)))
    items = "".join('<a href="%s" target="_blank" rel="noopener noreferrer">%s<div class="small">%s &middot; %s</div></a>' % (e(n["url"]), e(n["title"]), e(n["source"]), e(n["date"])) for n in news)
    out.append('<div class="panel"><h3>In the news, past 7 days</h3><div class="news" style="margin-top:6px">%s</div><div class="small" style="margin-top:8px">Headlines via Google News RSS</div></div>' % (
        items or '<p class="small" style="margin:6px 0 0">No headlines found in the past 7 days, or the news source did not respond this run.</p>'))
    out.append('</section>')
    return "".join(out)


# ------------------------------------------------------------------ head to head table
def h2h_html(red, blue):
    def g(p, *path):
        o = p
        for k in path:
            if not isinstance(o, dict) or o.get(k) is None:
                return None
            o = o[k]
        return o
    days = lambda p, ed: None
    M = [("UFC record", lambda p: ("%d-%d-%d" % (p["record"]["w"], p["record"]["l"], p["record"]["d"])) if p.get("record") else None, None, None),
         ("Age", lambda p: g(p, "tape", "age"), None, lambda v: F.f1(v)),
         ("Reach", lambda p: g(p, "tape", "reach"), "high", lambda v: '%d"' % v),
         ("Strikes landed / min", lambda p: g(p, "rates", "slpm"), "high", F.f1),
         ("Striking accuracy", lambda p: g(p, "rates", "acc"), "high", pc),
         ("Strikes absorbed / min", lambda p: g(p, "rates", "sapm"), "low", F.f1),
         ("Striking defense", lambda p: g(p, "rates", "def"), "high", pc),
         ("Takedowns / 15", lambda p: g(p, "rates", "td15"), "high", F.f1),
         ("Takedown defense", lambda p: g(p, "rates", "tddef"), "high", pc),
         ("Submission attempts / 15", lambda p: g(p, "rates", "sub15"), "high", F.f1),
         ("Control share", lambda p: g(p, "rates", "ctrl"), "high", pc),
         ("Knockdowns / fight", lambda p: g(p, "rates", "kd_pf"), "high", lambda v: F.f1(v, 2)),
         ("Knockdowns absorbed", lambda p: g(p, "durability", "kd_abs_pf"), "low", lambda v: F.f1(v, 2)),
         ("Finish rate of wins", lambda p: g(p, "finish", "finish_rate"), None, pc),
         ("Went to decision", lambda p: g(p, "finish", "dec_rate"), None, pc),
         ("Opponent strength", lambda p: g(p, "sos", "avg_opp_win"), "high", pc),
         ("Late-round output", lambda p: g(p, "cardio", "ratio"), "high", pc)]
    out = ['<div class="h2h"><div class="hd r" style="text-align:right">%s</div><div></div><div class="hd b">%s</div>' % (e(red["name"].split()[-1]), e(blue["name"].split()[-1]))]
    shown = 0
    for label, fn, better, fmt in M:
        a, b = fn(red), fn(blue)
        if a is None and b is None:
            continue
        shown += 1
        fa = "n/a" if a is None else (fmt(a) if fmt else str(a))
        fb = "n/a" if b is None else (fmt(b) if fmt else str(b))
        wa = wb = ""
        ba = bb = ""
        if isinstance(a, (int, float)) and isinstance(b, (int, float)) and (a > 0 or b > 0):
            mx = max(a, b) or 1
            ba, bb = '<i style="width:%d%%"></i>' % round(a / mx * 100), '<i style="width:%d%%"></i>' % round(b / mx * 100)
            if better and a != b:
                aw = (a > b) if better == "high" else (a < b)
                wa, wb = (" win", "") if aw else ("", " win")
        out.append('<div class="vl%s">%s%s</div><div class="lbl">%s</div><div class="vr%s">%s%s</div>' % (wa, e(fa), ba, e(label), wb, e(fb), bb))
    out.append('</div>')
    return "".join(out), shown


def common_html(red, blue, extra):
    rn, bn = red["name"].split()[-1], blue["name"].split()[-1]
    out = []
    for pm in extra.get("prior", []):
        who = red["name"] if pm["res"] == "W" else blue["name"] if pm["res"] == "L" else "No winner"
        out.append('<div class="row"><span>Fought before (%s)</span><b>%s, %s</b></div>' % (e(pm["date"] or "date n/a"), e(who), e(pm["method"].strip())))
    for c in extra.get("common", []):
        f = lambda x: "%s, %s%s" % ({"W": "won", "L": "lost", "D": "drew"}.get(x["res"], x["res"]), e(x["method"].strip().replace("Decision - ", "dec ")), (" " + (x["date"] or "")[:4]) if x.get("date") else "")
        out.append('<div class="row" style="display:block"><b style="display:block;text-align:left">Common opponent: %s</b><span class="small">%s %s &middot; %s %s</span></div>' % (
            e(c["opp"]), e(rn), f(c["red"]), e(bn), f(c["blue"])))
    return "".join(out) or '<p class="small" style="margin:0">No prior meeting and no common opponents in the UFC data.</p>'


def flags_html(flags):
    if not flags:
        return '<p class="small" style="margin:0">Nothing unusual found in the data.</p>'
    cls = {"red": "t-red", "amber": "t-amber", "blue": "t-blue", "green": "t-green"}
    out = []
    for f in flags:
        tx = e(f["text"])
        if f.get("url") and f["url"] != "#":
            tx = '<a href="%s" target="_blank" rel="noopener noreferrer">%s</a>' % (e(f["url"]), tx)
        out.append('<div class="flag"><span class="tag %s">%s</span><span class="tx">%s</span><span class="src">Source: %s</span></div>' % (cls.get(f["level"], ""), e(f["tag"]), tx, e(f["src"])))
    return "".join(out)


def markets_html(red, blue, m):
    mo, ro = m.get("method_odds"), m.get("round_odds")
    if not (mo or ro):
        return ""
    from common import to_ml
    rows = []
    if mo:
        labels = {"ko": "by KO/TKO", "sub": "by submission", "dec": "by decision"}
        for side, p in (("red", red), ("blue", blue)):
            for k, lab in labels.items():
                v = to_ml(mo.get("%s_%s" % (side, k)))
                if v:
                    rows.append((p["name"] + " " + lab, v))
    if ro:
        line = ro.get("line", "")
        for k, lab in (("over", "Over %s rounds" % line), ("under", "Under %s rounds" % line)):
            v = to_ml(ro.get(k))
            if v:
                rows.append((lab, v))
    if not rows:
        return ""
    body = "".join("<tr><td>%s</td><td>%s</td><td>%s</td></tr>" % (e(a), fmt_ml(v), pc(ml_to_prob(v), 1)) for a, v in rows)
    return ('<div class="panel"><h3>Method and round markets</h3><div class="tw" style="margin-top:6px"><table class="t"><tr><th>Outcome</th><th>Price</th><th>Implied</th></tr>%s</table></div>'
            '<div class="small" style="margin-top:6px">Entered by hand in manual.json. The free feeds do not carry these markets. Implied chances include the book\'s margin.</div></div>' % body)


# ------------------------------------------------------------------ bout page
FEM = {}


def wc_disp(bout, female):
    """Weight class label with the Women's prefix when it is a women's bout and the feed left it off."""
    wc = bout.get("weight_class") or "Weight n/a"
    return wc if (not female or F.is_female_wc(wc) or wc == "Weight n/a" or "catch" in wc.lower()) else "Women's " + wc


def bout_page(card, bout, idx, order, hist, books, fighters, news, extra, manual, demo):
    ev = card["event"]
    red, blue = fighters[bout["red"]["name"]], fighters[bout["blue"]["name"]]
    rn, bn = F.weight_note(red, bout["weight_class"]), F.weight_note(blue, bout["weight_class"])
    fem = F.is_female_bout(bout, red, blue)
    ed = dt.date.fromisoformat(ev["date"])
    keys = F.matchup(red, blue, ed)
    flags = FL.bout_flags(bout, red, blue, ev, news, manual, extra)
    h = hist.get("bouts", {}).get(bout["id"], {"points": []})
    bk = books.get("bouts", {}).get(bout["id"], {"books": {}})
    m = (manual or {}).get("bouts", {}).get(bout["id"], {})
    meta = {"id": bout["id"], "red": bout["red"]["name"], "blue": bout["blue"]["name"], "start": ev["start"], "live": LIVE_BASE,
            "updated": hist.get("updated"), "event": ev["name"], "date": ev["date"]}
    gv = glow_vars(bout["order"] - 1)
    tags = ['<span class="tag t-red">%s</span>' % e(bout["segment"] or "Card"), '<span class="tag">%s &middot; %d rounds</span>' % (e(wc_disp(bout, fem)), bout["rounds"]),
            '<span class="tag">Fight %d of %d</span>' % (idx + 1, len(order))]
    if rn["outside"]:
        tags.append('<span class="tag t-amber">%s outside normal weight</span>' % e(bout["red"]["name"].split()[-1]))
    if bn["outside"]:
        tags.append('<span class="tag t-amber">%s outside normal weight</span>' % e(bout["blue"]["name"].split()[-1]))
    o = []
    if demo:
        o.append('<div class="alert warn"><b>DEMO DATA.</b> Fictional fighters, numbers, books and line moves.</div>')
    o.append('<div class="panel" style="%s;border-color:rgba(var(--c),.7);box-shadow:0 0 18px rgba(var(--c),.45),0 0 46px rgba(var(--c),.2)"><div class="tags">%s</div>'
             '<div style="display:flex;flex-wrap:wrap;justify-content:space-between;gap:10px;margin-top:10px">'
             '<div class="blk" style="font-size:clamp(24px,5.2vw,42px);line-height:1.1;color:var(--red)">%s</div>'
             '<div class="blk" style="font-size:clamp(24px,5.2vw,42px);line-height:1.1;color:var(--blue);text-align:right">%s</div></div>'
             '<div class="small" style="margin-top:6px">%s</div></div>' % (gv, "".join(tags), e(bout["red"]["name"]), e(bout["blue"]["name"]), when_label(ev["start"])))
    o.append('<nav class="subnav"><a href="#overview">Overview</a><a href="#line">Line</a><a href="#compare">Compare</a><a href="#fighters">Fighters</a><a href="#fit">Matchup</a><a href="#pick">My pick</a></nav>')
    # overview
    tile = lambda k, vid, nid: '<div class="tile"><span class="k">%s</span><span class="v" id="%s">&ndash;</span><span class="n" id="%s"></span></div>' % (k, vid, nid)
    o.append('<section class="sec" id="overview"><div class="sech"><h2>Overview</h2><span class="small">Market snapshot and things to check</span></div>'
             '<div class="tiles">%s%s%s%s</div><div class="panel"><h3>Things to check</h3><div style="margin-top:4px">%s</div></div></section>' % (
                 tile("Current line", "mk-line", "mk-line-n"), tile("Market win chance", "mk-fair", "mk-fair-n"), tile("Book margin", "mk-vig", "mk-vig-n"), tile("Move since open", "mk-move", "mk-move-n"), flags_html(flags)))
    # line
    price = ('<div class="panel"><h3>Price check</h3><p class="small" style="margin:4px 0 10px">Type the price you are being offered. The line is pre-filled from the tracker.</p>'
             '<div class="fgrid"><label class="f">Side<select id="pc-side"><option value="r">%s</option><option value="b">%s</option></select></label>'
             '<label class="f">Odds<input id="pc-odds" inputmode="numeric" placeholder="-150"></label>'
             '<label class="f">Stake ($)<input id="pc-stake" type="number" min="0" step="1" value="10"></label>'
             '<label class="f">Your win chance %%<input id="pc-ch" type="number" min="1" max="99" step="1" placeholder="optional"></label>'
             '<label class="f">Bankroll ($)<input id="pc-bank" type="number" min="0" step="10" placeholder="optional"></label></div>'
             '<div class="out" id="pc-out" style="margin-top:12px"></div></div>' % (e(bout["red"]["name"]), e(bout["blue"]["name"])))
    o.append('<section class="sec" id="line"><div class="sech"><h2>Line</h2><span class="small" id="chk"></span></div>'
             '<div class="panel stack"><div class="legend"><span><i class="dot" style="background:var(--red)"></i>%s</span><span><i class="dot" style="background:var(--blue)"></i>%s</span></div>'
             '<div class="chartbox" id="chart"></div><div class="small">Moneyline, American odds. A dot marks each moment the line changed; the line steps to the new price and carries forward until the next change. '
             'Hover or tap a dot for its time. Checked every 5 minutes in the 7 days before the fight (GitHub may delay scheduled runs, so a gap is not always a quiet market).</div></div>'
             '<div class="two"><div class="stack"><div class="panel"><h3>Fast moves</h3><div id="sharp" style="margin-top:4px"></div></div>'
             '<div class="panel"><h3>Prices by source</h3><div id="bk" style="margin-top:8px"></div></div>%s</div>%s</div></section>' % (
                 e(bout["red"]["name"]), e(bout["blue"]["name"]), markets_html(red, blue, m), price))
    # compare
    h2, shown = h2h_html(red, blue)
    o.append('<section class="sec" id="compare"><div class="sech"><h2>Head to head</h2><span class="small">Brighter bar = edge on that measure</span></div><div class="panel">%s</div></section>' % (
        h2 if shown else '<div class="panel small">Not enough UFC history to compare.</div>'))
    # fighters
    o.append('<section class="sec" id="fighters"><div class="sech"><h2>The fighters</h2></div><div class="cols">%s%s</div></section>' % (
        side_html(red, "red", bout, news.get(bout["red"]["name"], []), rn), side_html(blue, "blue", bout, news.get(bout["blue"]["name"], []), bn)))
    # fit
    kh = "".join('<div class="row" style="display:block"><b style="display:block;text-align:left">%s</b><span style="color:var(--text)">%s</span></div>' % (e(a), e(b)) for a, b in keys)
    o.append('<section class="sec" id="fit"><div class="sech"><h2>How the styles play</h2></div><div class="two"><div class="panel"><h3>Style matchup</h3>%s'
             '<div class="small" style="margin-top:8px">Generated by fixed rules from the numbers above; it spots matchups, it does not predict winners.</div></div>'
             '<div class="panel"><h3>Prior meetings and common opponents</h3><div style="margin-top:4px">%s</div></div></div></section>' % (
                 kh or '<p class="small">Not enough stat history on one or both fighters to compare styles.</p>', common_html(red, blue, extra or {})))
    # pick
    o.append('<section class="sec" id="pick"><div class="sech"><h2>My pick</h2><span class="small">Saved on this device only</span></div><div class="panel stack">'
             '<div class="btnrow"><button class="btn red" id="pk-red" type="button">Back %s</button><button class="btn blue" id="pk-blue" type="button">Back %s</button><button class="btn" id="pk-pass" type="button">Pass</button></div>'
             '<div class="fgrid"><label class="f">Odds taken<input id="pk-odds" inputmode="numeric" placeholder="current line"></label><label class="f">Stake ($)<input id="pk-stake" type="number" min="0" step="1" value="10"></label>'
             '<label class="f" style="grid-column:span 2">Note<input id="pk-note" maxlength="200" placeholder="Why this pick?"></label></div>'
             '<div id="pk-saved"></div><div class="small">Saved picks appear on the <a href="../picks.html">My picks</a> page, where you can settle them and combine them into a parlay.</div></div></section>' % (
                 e(bout["red"]["name"].split()[-1]), e(bout["blue"]["name"].split()[-1])))
    # pager
    pv = order[idx - 1] if idx > 0 else None
    nx = order[idx + 1] if idx + 1 < len(order) else None
    pg = ('<nav class="pager" aria-label="Fights"><a id="prev-link" %s><span class="k">&larr; Previous</span><span class="blk" style="font-size:14px">%s</span></a>'
          '<a class="mid" href="../card.html"><span class="k">Contents</span><span>%d / %d</span></a>'
          '<a id="next-link" class="nx" %s><span class="k">Next &rarr;</span><span class="blk" style="font-size:14px">%s</span></a></nav>' % (
              ('href="%s.html"' % e(pv["id"])) if pv else 'class="off"', ("%s vs %s" % (e(pv["red"]["name"].split()[-1]), e(pv["blue"]["name"].split()[-1]))) if pv else "",
              idx + 1, len(order),
              ('href="%s.html"' % e(nx["id"])) if nx else 'class="off"', ("%s vs %s" % (e(nx["red"]["name"].split()[-1]), e(nx["blue"]["name"].split()[-1]))) if nx else ""))
    o.append(pg)
    o.append('<p class="foot">Tip: swipe left or right, or use the arrow keys, to turn the page. Bout ID for manual.json: <code>%s</code></p>' % e(bout["id"]))
    scripts = ('<script id="meta" type="application/json">%s</script><script id="hist" type="application/json">%s</script><script id="books" type="application/json">%s</script>'
               '<script>%s%s%s</script>' % (jdump(meta), jdump(h), jdump(bk), TZ_JS, "var ROOT='../';" + A.COMMON_JS, A.BOUT_JS))
    return page("%s vs %s · The Spit Bucket" % (bout["red"]["name"], bout["blue"]["name"]), "".join(o), root="../", active="card", scripts=scripts)


# ------------------------------------------------------------------ picks + archive
def picks_page():
    body = ('<div class="sec"><div class="sech"><h2>My picks</h2><span class="small">Saved on this device only</span></div><div id="sum"></div>'
            '<div class="panel" id="rows"></div>'
            '<div class="panel" id="parlay" hidden><h3>Parlay builder</h3><div id="pl-body" style="margin-top:8px"></div></div>'
            '<p class="small">Picks are stored in this browser. Clearing site data, or using a different device, starts you fresh. Results are marked by you; nothing here is checked against real outcomes.</p></div>')
    scripts = '<script>var ROOT="";%s%s</script>' % (A.COMMON_JS, A.PICKS_JS)
    return page("My picks · The Spit Bucket", body, active="picks", scripts=scripts)


def spark(points):
    pts = [(parse_iso(t).timestamp(), ml) for t, ml in points]
    if len(pts) < 2:
        return ""
    t0, t1 = pts[0][0], pts[-1][0]
    ps = [ml_to_prob(m) for _, m in pts]
    lo, hi = min(ps), max(ps)
    span = (hi - lo) or .01
    X = lambda t: 2 + (t - t0) / ((t1 - t0) or 1) * 156
    Y = lambda p: 30 - (p - lo) / span * 26
    d = "M%.1f %.1f" % (X(pts[0][0]), Y(ps[0]))
    for (t, _), p in zip(pts[1:], ps[1:]):
        d += " H%.1f V%.1f" % (X(t), Y(p))
    return '<svg viewBox="0 0 160 34" width="160" height="34" role="img" aria-label="Line movement"><path d="%s" fill="none" stroke="#ff5a4d" stroke-width="2"/></svg>' % d


def archive_page(arch):
    evs = (arch or {}).get("events", [])
    body = ['<div class="sec"><div class="sech"><h2>Past cards</h2><span class="small">Opening and closing lines, with results when available</span></div>']
    if not evs:
        body.append('<div class="panel"><p class="small" style="margin:0">No past cards yet. Each card is saved automatically once it has started, so this page fills in after your first event.</p></div>')
    for i, ev in enumerate(evs):
        fav_ok = fav_n = 0
        rows = []
        for b in ev["bouts"]:
            op, cl, r = b.get("open"), b.get("close"), b.get("result")
            move = ""
            if op and cl:
                a, z = ml_to_prob(op[0]) / (ml_to_prob(op[0]) + ml_to_prob(op[1])), ml_to_prob(cl[0]) / (ml_to_prob(cl[0]) + ml_to_prob(cl[1]))
                move = "%+.1f pts toward %s" % ((z - a) * 100, b["red"].split()[-1] if z > a else b["blue"].split()[-1]) if abs(z - a) >= .0005 else "No move"
            if r and r.get("winner") and cl:
                fav = b["red"] if cl[0] < cl[1] else b["blue"]
                fav_n += 1
                fav_ok += 1 if norm_eq(fav, r["winner"]) else 0
            res = "Result pending" if not r else ("%s by %s, R%s %s" % (r["winner"], r["method"].replace("Decision - ", "dec ").strip(), r["round"], r["time"]) if r.get("winner") else "No winner (%s)" % r["method"])
            rows.append('<tr><td>%s vs %s<div class="small">%s</div></td><td>%s</td><td>%s</td><td class="small">%s</td><td>%s</td><td>%s</td></tr>' % (
                e(b["red"]), e(b["blue"]), e(b.get("weight_class") or ""), (fmt_ml(op[0]) + " / " + fmt_ml(op[1])) if op else "n/a", (fmt_ml(cl[0]) + " / " + fmt_ml(cl[1])) if cl else "n/a",
                e(move), e(res), spark(b.get("points") or [])))
        summ = "Favorites (by closing line) won %d of %d decided fights." % (fav_ok, fav_n) if fav_n else "Results not yet in the stats source."
        body.append('<details class="panel"%s><summary style="cursor:pointer;font-weight:600;min-height:44px;display:flex;align-items:center;gap:10px"><span class="blk">%s</span><span class="small">%s</span></summary>'
                    '<p class="small">%s</p><div class="tw"><table class="t"><tr><th>Fight</th><th>Open</th><th>Close</th><th>Move</th><th>Result</th><th>Line</th></tr>%s</table></div></details>' % (
                        " open" if i == 0 else "", e(ev["name"]), e(ev["date"]), e(summ), "".join(rows)))
    body.append('<p class="small">Lines are the ones this site tracked (see the notes on each line page), not official closing lines. Results come from the UFCStats mirror, which refreshes daily.</p></div>')
    return page("Past cards · The Spit Bucket", "".join(body), active="archive", scripts='<script>var ROOT="";%s</script>' % A.COMMON_JS)


def norm_eq(a, b):
    from common import norm
    return norm(a) == norm(b) or norm(a).split()[-1] == norm(b).split()[-1]


# ------------------------------------------------------------------ main
def main():
    card = load_json(DATA / "card.json")
    fighters = (load_json(DATA / "fighters.json") or {}).get("fighters", {})
    hist = load_json(DATA / "history.json", {"bouts": {}}) or {"bouts": {}}
    books = load_json(DATA / "books.json", {"bouts": {}}) or {"bouts": {}}
    news = load_json(DATA / "news.json", {}) or {}
    extra = load_json(DATA / "bouts_extra.json", {}) or {}
    FEM.update({k: bool(v.get("female")) for k, v in extra.items() if isinstance(v, dict)})
    arch = load_json(DATA / "archive.json", {"events": []})
    demo = bool(card and card["event"].get("source") == "demo")
    manual = load_json(DATA / "manual_demo.json", {}) if demo else load_json(ROOT / "manual.json", {})
    if SITE.exists():
        shutil.rmtree(SITE)
    (SITE / "bout").mkdir(parents=True)
    (SITE / ".nojekyll").write_text("")
    for d in ("static", "photos"):
        src = ROOT / d
        if src.exists():
            for f in src.iterdir():
                if f.is_file() and f.name.lower() != "readme.txt":
                    dest = SITE if d == "static" else SITE / "photos"
                    dest.mkdir(exist_ok=True)
                    shutil.copy(f, dest / f.name)
    (SITE / "index.html").write_text(cover(card), encoding="utf-8")
    (SITE / "picks.html").write_text(picks_page(), encoding="utf-8")
    (SITE / "archive.html").write_text(archive_page(arch), encoding="utf-8")
    if not card:
        (SITE / "card.html").write_text(page("Contents", '<div class="panel"><h2>No card yet</h2><p>No upcoming card was found. See README: fill in card_override.json.</p></div>', active="card"), encoding="utf-8")
        return
    order = [b for b in card["bouts"] if b["red"]["name"] in fighters and b["blue"]["name"] in fighters]
    for b in card["bouts"]:
        if b not in order:
            print("  skip %s: no fighter profile (run fighters.py)" % b["id"])
    (SITE / "card.html").write_text(card_page(card, hist, demo, order), encoding="utf-8")
    for i, b in enumerate(order):
        (SITE / "bout" / (b["id"] + ".html")).write_text(bout_page(card, b, i, order, hist, books, fighters, news, extra.get(b["id"], {}), manual, demo), encoding="utf-8")
    print("built cover, contents, %d fight pages, picks and archive -> %s" % (len(order), SITE))


if __name__ == "__main__":
    main()
