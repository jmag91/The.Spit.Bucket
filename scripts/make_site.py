#!/usr/bin/env python3
"""Build the static site into ./site from data/*.json.   python scripts/build.py"""
import datetime as dt
import html
import json
import os
import shutil
import sys
import textwrap
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fighters as F  # noqa: E402
from common import DATA, ROOT, load_json, ml_to_prob, parse_iso, slug  # noqa: E402

SITE = ROOT / "site"
REPO = os.environ.get("GITHUB_REPOSITORY", "")
LIVE_URL = ("https://raw.githubusercontent.com/%s/data/history.json" % REPO) if REPO else ""
e = html.escape

CSS = """
:root{--bg:#141413;--panel:#1d1d1b;--panel2:#242422;--line:#3c3c38;--text:#ecebe6;--mute:#a9a8a0;--red:#ff5a4d;--blue:#6aaeff;
--amber:#f2c75c;--green:#6fdc9a;--redbg:#4a2420;--bluebg:#1f3550;--amberbg:#3d3416;--greenbg:#1d3a2b;--neutralbg:#33332f}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font:16px/1.5 Inter,system-ui,sans-serif}
a{color:var(--blue)}a:hover{color:#a9d0ff}
.wrap{max-width:1120px;margin:0 auto;padding:16px 16px 56px;display:flex;flex-direction:column;gap:16px}
.disp{font-family:'Oswald','Bebas Neue','Arial Narrow',Impact,sans-serif;text-transform:uppercase;letter-spacing:.02em}
.nav{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:8px}
.nav a{display:inline-flex;align-items:center;min-height:44px}
.panel{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:18px}
.tag{display:inline-flex;align-items:center;min-height:22px;padding:2px 8px;border-radius:6px;font-size:11px;font-weight:700;letter-spacing:.05em;text-transform:uppercase;background:var(--neutralbg);color:#d8d7d0}
.t-red{background:var(--redbg);color:var(--red)}.t-blue{background:var(--bluebg);color:var(--blue)}.t-amber{background:var(--amberbg);color:var(--amber)}.t-green{background:var(--greenbg);color:var(--green)}
.tags{display:flex;flex-wrap:wrap;gap:6px}
h2{font-size:22px;margin:0}h3{font-size:15px;margin:0;color:var(--mute);text-transform:uppercase;letter-spacing:.07em}
.src{font-size:11px;color:var(--mute);text-transform:uppercase;letter-spacing:.06em;font-weight:600}
.cols{display:grid;grid-template-columns:1fr 1fr;gap:16px;align-items:start}
@media(max-width:760px){.cols{grid-template-columns:1fr}}
.side{display:flex;flex-direction:column;gap:14px;min-width:0}
.row{display:flex;justify-content:space-between;gap:12px;padding:7px 0;border-bottom:1px solid var(--line);font-size:14px}
.row:last-child{border:0}.row span:first-child{color:var(--mute)}.row b{font-variant-numeric:tabular-nums;font-weight:600;text-align:right}
.alert{border-radius:10px;padding:12px 14px;font-size:14px;border:1px solid}
.alert.warn{background:var(--amberbg);border-color:#6b5a22;color:var(--amber)}
.alert.ok{background:var(--panel2);border-color:var(--line);color:#d8d7d0}
.form{display:flex;flex-wrap:wrap;gap:6px}.form>div{flex:1 1 120px;min-width:0;background:var(--panel2);border:1px solid var(--line);border-radius:8px;padding:8px;font-size:13px}
.res{display:inline-flex;justify-content:center;width:24px;border-radius:6px;font-weight:800;font-size:12px;padding:2px 0}
.small{font-size:13px;color:var(--mute)}
.bar{height:8px;border-radius:4px;background:var(--panel2);overflow:hidden;display:flex}
.news a{display:block;padding:8px 0;border-bottom:1px solid var(--line);text-decoration:none;color:var(--text);font-size:14px}
.news a:last-child{border:0}.news a:hover{color:var(--blue)}
.blk{font-family:'Russo One','Arial Black',Impact,sans-serif;font-weight:400;text-transform:uppercase;letter-spacing:.01em}
.blk .small,.n .small{font-family:Inter,system-ui,sans-serif;text-transform:none;letter-spacing:0}
/* matchup buttons: glossy raised bubbles, each with its own glow colour (--c = r,g,b ; --cl = lighter r,g,b) */
.bout{--c:255,59,46;--cl:255,150,140;display:flex;flex-wrap:wrap;align-items:center;gap:10px 18px;text-decoration:none;color:var(--text);position:relative;
padding:20px 24px;border-radius:26px;border:1px solid rgba(var(--cl),.55);
background:radial-gradient(110% 80% at 28% -10%,rgba(255,255,255,.30) 0,rgba(255,255,255,0) 52%),
linear-gradient(180deg,rgba(var(--c),.62) 0,rgba(var(--c),.26) 50%,rgba(var(--c),.10) 100%),#150c0b;
box-shadow:inset 0 2px 2px rgba(255,255,255,.6),inset 0 -14px 22px rgba(0,0,0,.5),inset 0 0 0 1px rgba(255,255,255,.08),
0 9px 0 rgba(var(--c),.38),0 0 20px rgba(var(--c),.6),0 0 54px rgba(var(--c),.3),0 18px 24px rgba(0,0,0,.65);
transition:transform .14s ease,box-shadow .14s ease;animation:neon 3.2s ease-in-out infinite}
.bout::before{content:"";position:absolute;left:5%;right:5%;top:5px;height:30%;border-radius:22px 22px 60% 60%/22px 22px 36% 36%;
background:linear-gradient(180deg,rgba(255,255,255,.26),rgba(255,255,255,0));pointer-events:none}
.bout>*{position:relative}
.bout:hover{transform:translateY(-4px);color:var(--text);box-shadow:inset 0 2px 2px rgba(255,255,255,.7),inset 0 -14px 22px rgba(0,0,0,.45),inset 0 0 0 1px rgba(255,255,255,.12),
0 13px 0 rgba(var(--c),.38),0 0 30px rgba(var(--c),.85),0 0 74px rgba(var(--c),.45),0 24px 28px rgba(0,0,0,.65)}
.bout:active{transform:translateY(8px);box-shadow:inset 0 2px 2px rgba(255,255,255,.5),inset 0 -8px 14px rgba(0,0,0,.5),0 1px 0 rgba(var(--c),.38),0 0 18px rgba(var(--c),.7),0 4px 8px rgba(0,0,0,.6)}
.bout:focus-visible{outline:3px solid #fff;outline-offset:5px}
.bout .go{flex:0 0 100%;text-align:center;font-size:11px;letter-spacing:.2em;text-transform:uppercase;color:rgb(var(--cl));font-weight:700;text-shadow:0 1px 2px rgba(0,0,0,.6)}
@keyframes neon{0%,100%{filter:brightness(1)}50%{filter:brightness(1.1)}}
@media(prefers-reduced-motion:reduce){.bout{animation:none;transition:none}.bulb{animation:none!important}}
.hdr{display:flex;align-items:center;gap:14px}.avatar{flex:0 0 auto;width:84px;height:84px;border-radius:50%;object-fit:cover;object-position:top;border:3px solid var(--line);background:var(--panel2)}
.avatar.red{border-color:var(--red)}.avatar.blue{border-color:var(--blue)}
.sign svg{display:block;width:100%;max-width:1000px;margin:0 auto;height:auto;border-radius:16px;border:1px solid #4a1a3d;box-shadow:0 0 30px rgba(255,63,164,.25)}
.bulb{animation:bulb 1.4s steps(1) infinite}
@keyframes bulb{0%{opacity:1}50%{opacity:.25}100%{opacity:1}}
.install{margin-top:8px;display:flex;flex-direction:column;align-items:center;gap:8px;text-align:center;padding:12px 0 4px}
.install button{font:600 15px Inter,system-ui,sans-serif;color:var(--text);background:var(--panel2);border:1px solid #66665e;border-radius:10px;min-height:48px;padding:0 22px;cursor:pointer}
.install button:hover{border-color:var(--red)}
dialog{background:var(--panel);color:var(--text);border:1px solid var(--line);border-radius:12px;max-width:min(440px,92vw);padding:20px}
dialog::backdrop{background:rgba(0,0,0,.65)}dialog button{font:600 15px Inter,sans-serif;min-height:44px;padding:0 20px;border-radius:8px;border:1px solid var(--line);background:var(--panel2);color:var(--text);cursor:pointer}

.bout .n{flex:1 1 200px;min-width:0;font-size:19px;line-height:1.2;text-shadow:0 2px 3px rgba(0,0,0,.55)}
.mid{flex:0 1 200px;text-align:center;font-size:13px;color:var(--mute)}
.bout .mid,.bout .n .small{color:#f3e6e4;text-shadow:0 1px 2px rgba(0,0,0,.7)}
@media(max-width:600px){.bout .n,.bout .n[style]{flex:1 1 100%!important;text-align:left!important}.mid{flex:1 1 100%;order:3}.bout .n:last-of-type{order:2}.bout .go{order:4}.bout{gap:8px}}
.chartbox{position:relative;width:100%}
svg text{font-family:Inter,system-ui,sans-serif}
.legend{display:flex;flex-wrap:wrap;gap:6px 18px;font-size:13px}
.dot{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:6px}
/* cover */
.cover{min-height:100vh;display:flex;align-items:center;justify-content:center;text-align:center;padding:24px;position:relative;overflow:hidden;
background:radial-gradient(ellipse at 50% 38%,#2a1412 0,#141413 62%)}
.cover svg.oct{position:absolute;inset:0;margin:auto;width:min(120vmin,1100px);height:auto;opacity:.16}
.cover .in{position:relative;display:flex;flex-direction:column;align-items:center;gap:28px}
.kick{font-size:13px;letter-spacing:.42em;color:var(--mute);text-transform:uppercase}
.title{font-family:'Anton','Oswald',Impact,'Arial Narrow',sans-serif;text-transform:uppercase;line-height:.92;margin:0;font-weight:400;
font-size:clamp(56px,15vw,168px);letter-spacing:.01em;transform:skewX(-8deg);color:#f6f5f0;
text-shadow:0 3px 0 #b1241b,0 6px 0 #6e1510,0 12px 30px rgba(255,60,45,.35)}
.title span{display:block}.title .r{color:var(--red)}
.rule{width:min(520px,70vw);height:4px;background:linear-gradient(90deg,transparent,var(--red),transparent)}
.enter{font-family:'Oswald',Impact,sans-serif;text-transform:uppercase;letter-spacing:.14em;font-size:20px;font-weight:600;color:#fff;
background:#d9241a;border:2px solid #ff6a5e;border-radius:6px;padding:16px 40px;min-height:56px;text-decoration:none;display:inline-flex;align-items:center;
box-shadow:0 0 12px #ff3b2e,0 0 32px rgba(255,59,46,.65),0 0 70px rgba(255,59,46,.35),inset 0 0 14px rgba(255,150,140,.35);
animation:glow 2.4s ease-in-out infinite;transition:transform .15s}
.enter:hover{color:#fff;transform:scale(1.04)}.enter:focus-visible{outline:3px solid #fff;outline-offset:4px}
@keyframes glow{0%,100%{box-shadow:0 0 12px #ff3b2e,0 0 32px rgba(255,59,46,.65),0 0 70px rgba(255,59,46,.35),inset 0 0 14px rgba(255,150,140,.35)}
50%{box-shadow:0 0 18px #ff5a4d,0 0 46px rgba(255,59,46,.85),0 0 100px rgba(255,59,46,.5),inset 0 0 18px rgba(255,170,160,.5)}}
@media(prefers-reduced-motion:reduce){.enter{animation:none}}
.fine{font-size:12px;color:var(--mute);max-width:46ch}
"""

FONTS = '<link href="https://fonts.googleapis.com/css2?family=Anton&family=Inter:wght@400;500;600;700&family=Oswald:wght@500;600;700&family=Russo+One&display=swap" rel="stylesheet">'


INSTALL_JS = r"""
(function(){
var btn=document.getElementById('install-btn'),box=document.getElementById('install'),dlg=document.getElementById('install-dlg'),msg=document.getElementById('install-msg'),dp=null;
if(window.matchMedia('(display-mode: standalone)').matches||navigator.standalone){box.hidden=true;return}
var ios=/iphone|ipad|ipod/i.test(navigator.userAgent)||(navigator.platform==='MacIntel'&&navigator.maxTouchPoints>1);
window.addEventListener('beforeinstallprompt',function(ev){ev.preventDefault();dp=ev});
window.addEventListener('appinstalled',function(){box.hidden=true});
btn.addEventListener('click',function(){
 if(dp){dp.prompt();dp.userChoice.then(function(){dp=null});return}
 msg.innerHTML=ios?'<ol style="margin:0;padding-left:20px"><li>Open this page in <b>Safari</b>.</li><li>Tap the <b>Share</b> button (square with an arrow).</li><li>Scroll down and tap <b>Add to Home Screen</b>, then <b>Add</b>.</li></ol>'
  :'<ol style="margin:0;padding-left:20px"><li>Open your browser menu (the <b>&#8942;</b> or <b>&#8943;</b> button).</li><li>Tap <b>Install app</b> or <b>Add to Home screen</b>.</li><li>Confirm.</li></ol><p class="small" style="margin:10px 0 0">If you do not see it, open this page in Chrome (Android) or Safari (iPhone).</p>';
 if(dlg.showModal)dlg.showModal();else alert('Use your browser menu: Add to Home screen.')});
if('serviceWorker' in navigator&&location.protocol.indexOf('http')===0){navigator.serviceWorker.register(ROOT+'sw.js').catch(function(){})}
})();
"""


def install_block(root):
    return ('<div class="wrap" style="padding-top:0"><div class="install" id="install"><button id="install-btn" type="button">Add The Spit Bucket to your phone</button>'
            '<span class="small">Opens like an app from your home screen.</span></div></div>'
            '<dialog id="install-dlg"><h2 class="disp" style="margin-bottom:10px">Add to your home screen</h2><div id="install-msg"></div>'
            '<form method="dialog" style="margin-top:16px"><button>Got it</button></form></dialog>'
            '<script>var ROOT=%s;%s</script>' % (json.dumps(root), INSTALL_JS))


def page(title, body, root="", extra_head="", css_extra=""):
    head = ('<link rel="manifest" href="%smanifest.webmanifest"><meta name="theme-color" content="#141413">'
            '<link rel="apple-touch-icon" href="%sapple-touch-icon.png"><link rel="icon" type="image/png" href="%sicon-192.png">'
            '<meta name="apple-mobile-web-app-capable" content="yes"><meta name="mobile-web-app-capable" content="yes">'
            '<meta name="apple-mobile-web-app-title" content="Spit Bucket"><meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">' % (root, root, root))
    return ('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
            '<title>%s</title>%s%s<style>%s%s</style>%s</head><body>%s%s</body></html>' % (
                e(title), head, FONTS, CSS, css_extra, extra_head, body, install_block(root)))


GLOWS = [(255, 59, 46), (40, 150, 255), (40, 220, 120), (176, 96, 255), (255, 190, 40),
         (30, 220, 230), (255, 70, 170), (255, 122, 30), (170, 230, 40), (110, 120, 255)]


def glow_vars(i):
    r, g, b = GLOWS[i % len(GLOWS)]
    lt = tuple(int(v + (255 - v) * .55) for v in (r, g, b))
    return "--c:%d,%d,%d;--cl:%d,%d,%d" % ((r, g, b) + lt)


def pc(x):
    return F.pc(x)


def fmt_ml(v):
    return "n/a" if v is None else ("+%d" % v if v > 0 else "%d" % v)


def when_label(iso_s):
    return '<time datetime="%s" data-local>%s</time>' % (e(iso_s or ""), e((iso_s or "")[:16].replace("T", " ") + " UTC"))


# ------------------------------------------------------------------ cover
def cover(card):
    pts = " ".join("%.1f,%.1f" % (500 + 480 * __import__("math").cos(__import__("math").radians(22.5 + 45 * i)),
                                 500 + 480 * __import__("math").sin(__import__("math").radians(22.5 + 45 * i))) for i in range(8))
    oct_svg = ('<svg class="oct" viewBox="0 0 1000 1000" aria-hidden="true"><polygon points="%s" fill="none" stroke="#ff5a4d" stroke-width="6"/>'
               '<polygon points="%s" fill="none" stroke="#ff5a4d" stroke-width="2" transform="translate(500 500) scale(.82) translate(-500 -500)"/></svg>' % (pts, pts))
    ev = card["event"] if card else None
    sub = ("%s &middot; %s" % (e(ev["name"]), e(ev["date"]))) if ev else "Fight card loading"
    body = ('<main class="cover">%s<div class="in"><div class="kick">Fight week briefing</div>'
            '<h1 class="title"><span>The Spit</span><span class="r">Bucket</span></h1><div class="rule"></div>'
            '<div class="kick" style="letter-spacing:.2em">%s</div>'
            '<a class="enter" href="card.html">Enter the Octagon</a>'
            '<p class="fine">Fan-made stats and line tracking. Not affiliated with or endorsed by any promotion. Not betting advice.</p></div></main>' % (oct_svg, sub))
    return page("The Spit Bucket", body)



# ------------------------------------------------------------------ billboard on a night-time strip (original illustration)
def billboard(ev):
    """An original illustration: a glowing billboard in front of a generic neon city skyline at night. The board carries the card
    name, venue and local start time (the time is filled in by the browser so it shows in the viewer's own time zone).
    No real buildings, logos or brands are drawn."""
    import random
    rnd = random.Random(11)
    name = (ev.get("name") or "Fight night").upper()
    lines = textwrap.wrap(name, 22) or [name]
    fs, step = 56, 64
    if len(lines) > 2:
        lines, fs, step = textwrap.wrap(name, 28)[:3], 44, 52
    venue = ev.get("venue") or "Location to be announced"
    vl = textwrap.wrap(venue, 34)[:(1 if len(lines) > 2 else 2)]
    neon = ["#ff3fa4", "#2fe6ff", "#ffd24a", "#a66bff", "#ff5a4d", "#4dff9a"]
    out = []
    # skyline: far layer, then nearer layer with neon edges, lit windows only
    x = -10
    layers = []
    while x < 1010:
        w = rnd.randint(44, 96)
        h = rnd.choice([150, 190, 230, 270, 320, 380, 230, 190])
        layers.append((x, w, h))
        x += w + rnd.randint(0, 8)
    far, wins = [], []
    for (bx, w, h) in layers:
        top = 540 - h
        far.append('<rect x="%d" y="%d" width="%d" height="%d" fill="#1b0d33"/>' % (bx, top, w, h))
        if rnd.random() < .6:
            c = rnd.choice(neon)
            far.append('<rect x="%d" y="%d" width="%d" height="4" fill="%s" filter="url(#nb)"/>' % (bx, top, w, c))
            if rnd.random() < .5:
                far.append('<rect x="%d" y="%d" width="4" height="%d" fill="%s" opacity=".8" filter="url(#nb)"/>' % (bx + w - 4, top, h * .6, c))
        for wy in range(top + 14, 530, 16):
            for wx in range(bx + 8, bx + w - 8, 12):
                if rnd.random() < .24:
                    wins.append('<rect x="%d" y="%d" width="5" height="7" fill="%s" opacity="%.2f"/>' % (wx, wy, rnd.choice(["#ffe9a8", "#fff", "#ffc4e8", "#bff4ff"]), rnd.uniform(.55, 1)))
    # generic observation wheel (circle, spokes, gondola lights) on the left, partly behind the board
    wheel = ['<g transform="translate(110 330)" opacity=".95"><circle r="120" fill="none" stroke="#2fe6ff" stroke-width="4" filter="url(#nb)"/><circle r="84" fill="none" stroke="#a66bff" stroke-width="2" opacity=".8"/>']
    for i in range(12):
        import math
        an = math.radians(i * 30)
        wheel.append('<line x1="0" y1="0" x2="%.1f" y2="%.1f" stroke="#2fe6ff" stroke-width="1.5" opacity=".6"/><circle cx="%.1f" cy="%.1f" r="6" fill="%s" filter="url(#nb)"/>' % (
            120 * math.cos(an), 120 * math.sin(an), 120 * math.cos(an), 120 * math.sin(an), neon[i % len(neon)]))
    wheel.append('</g><path d="M110 330 L70 540 M110 330 L150 540" stroke="#2fe6ff" stroke-width="4" opacity=".7" filter="url(#nb)"/>')
    stars = "".join('<circle cx="%d" cy="%d" r="%.1f" fill="#fff" opacity="%.2f"/>' % (rnd.randint(0, 1000), rnd.randint(0, 260), rnd.uniform(.6, 1.6), rnd.uniform(.3, .9)) for _ in range(60))
    # road: perspective light streaks
    road = []
    for i in range(14):
        xx = 500 + (i - 6.5) * 150
        road.append('<path d="M%d 540 L%d 640" stroke="%s" stroke-width="%d" opacity=".55"/>' % (500 + (i - 6.5) * 22, xx, "#ff3b3b" if i % 2 else "#fff3c4", 3 + i % 3))
    bokeh = "".join('<circle cx="%d" cy="%d" r="%d" fill="%s" opacity="%.2f" filter="url(#soft)"/>' % (
        rnd.randint(0, 1000), rnd.randint(380, 560), rnd.randint(7, 24), rnd.choice(neon), rnd.uniform(.18, .4)) for _ in range(30))
    refl = "".join('<rect x="%d" y="546" width="%d" height="%d" fill="%s" opacity="%.2f" filter="url(#soft)"/>' % (
        rnd.randint(0, 990), rnd.randint(3, 7), rnd.randint(40, 90), rnd.choice(neon), rnd.uniform(.25, .5)) for _ in range(34))
    photo = None
    for ext in PHOTO_EXT:
        if (ROOT / "photos" / ("vegas-background.%s" % ext)).exists():
            photo = "photos/vegas-background.%s" % ext
            break
    # billboard text
    y = 162
    t = ['<text x="500" y="%d" text-anchor="middle" font-size="22" letter-spacing="9" fill="#ff9ac8" font-weight="700">UP NEXT</text>' % y]
    for ln in lines:
        y += (10 + fs) if ln is lines[0] else step
        t.append('<text x="500" y="%d" text-anchor="middle" font-size="%d" fill="#fff" style="font-family:Anton,Oswald,Impact,sans-serif">%s</text>' % (y, fs, e(ln)))
    y += 14
    for ln in vl:
        y += 36 if ln is not vl[0] else 32
        t.append('<text x="500" y="%d" text-anchor="middle" font-size="31" fill="#ffd9ec">%s</text>' % (y, e(ln)))
    y += 54
    t.append('<text id="sg-time" data-iso="%s" x="500" y="%d" text-anchor="middle" font-size="40" font-weight="800" fill="#ffd24a">%s</text>' % (
        e(ev["start"]), y, e(ev["start"][:16].replace("T", " ") + " UTC")))
    bulbs, k = [], 0
    for bx in range(150, 860, 40):
        for by in (112, 458):
            bulbs.append('<circle class="bulb" cx="%d" cy="%d" r="6" fill="#fff0b8" filter="url(#bg)" style="animation-delay:%.1fs"/>' % (bx, by, 0 if k % 2 else .7))
            k += 1
    for by in range(152, 440, 40):
        for bx in (122, 878):
            bulbs.append('<circle class="bulb" cx="%d" cy="%d" r="6" fill="#fff0b8" filter="url(#bg)" style="animation-delay:%.1fs"/>' % (bx, by, 0 if k % 2 else .7))
            k += 1
    if photo:  # your own photo as the backdrop; a dark wash keeps the billboard readable
        backdrop = ('<image href="%s" x="0" y="0" width="1000" height="640" preserveAspectRatio="xMidYMid slice"/>'
                    '<rect width="1000" height="640" fill="#0a0414" opacity=".35"/>' % e(photo))
        bokeh = refl = ""
        road = []
    else:
        backdrop = ('<rect width="1000" height="640" fill="url(#sky)"/>%s<polygon points="230,540 270,540 400,0 330,0" fill="url(#beam)" opacity=".5"/>'
                    '<polygon points="770,540 730,540 600,0 670,0" fill="url(#beam)" opacity=".4"/>%s%s%s' % (stars, "".join(far), "".join(wins), "".join(wheel)))
    svg = ('<svg viewBox="0 0 1000 640" role="img" aria-label="%s" xmlns="http://www.w3.org/2000/svg">'
           '<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#07031a"/><stop offset=".55" stop-color="#2a0b3d"/><stop offset="1" stop-color="#8a1f4a"/></linearGradient>'
           '<linearGradient id="beam" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#fff" stop-opacity=".35"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
           '<linearGradient id="rd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a0f2e"/><stop offset="1" stop-color="#0a0510"/></linearGradient>'
           '<radialGradient id="halo" cx="50%%" cy="50%%" r="50%%"><stop offset="0" stop-color="#ff3fa4" stop-opacity=".55"/><stop offset="1" stop-color="#ff3fa4" stop-opacity="0"/></radialGradient>'
           '<filter id="nb" x="-50%%" y="-50%%" width="200%%" height="200%%"><feGaussianBlur stdDeviation="2.5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
           '<filter id="glow" x="-20%%" y="-20%%" width="140%%" height="140%%"><feGaussianBlur stdDeviation="7" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
           '<filter id="bg" x="-200%%" y="-200%%" width="500%%" height="500%%"><feGaussianBlur stdDeviation="3"/></filter>'
           '<filter id="soft" x="-100%%" y="-100%%" width="300%%" height="300%%"><feGaussianBlur stdDeviation="5"/></filter>'
           '<linearGradient id="haze" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ff5aa8" stop-opacity="0"/><stop offset="1" stop-color="#ff9a6b" stop-opacity=".42"/></linearGradient>'
           '<radialGradient id="vig" cx="50%%" cy="48%%" r="75%%"><stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".7"/></radialGradient></defs>'
           '%s'
           '<rect y="380" width="1000" height="162" fill="url(#haze)"/>%s'
           '<rect y="540" width="1000" height="100" fill="url(#rd)"/><rect y="536" width="1000" height="6" fill="#ff3fa4" opacity=".7" filter="url(#nb)"/>%s%s'
           '<rect width="1000" height="640" fill="url(#vig)"/>'
           '<ellipse cx="500" cy="290" rx="520" ry="230" fill="url(#halo)"/>'
           '<rect x="300" y="450" width="26" height="92" fill="#0e0817"/><rect x="674" y="450" width="26" height="92" fill="#0e0817"/>'
           '<g filter="url(#glow)"><rect x="130" y="120" width="740" height="330" rx="18" fill="#12060f" stroke="#ff3fa4" stroke-width="6"/></g>'
           '<rect x="130" y="120" width="740" height="330" rx="18" fill="#12060f" stroke="#ff8ac6" stroke-width="2"/>'
           '<rect x="146" y="136" width="708" height="298" rx="10" fill="none" stroke="#2fe6ff" stroke-width="2" opacity=".7"/>'
           '%s%s</svg>') % (e("%s, %s" % (name.title(), venue)), backdrop, bokeh, "".join(road), refl, "".join(bulbs), "".join(t))
    js = ("<script>(function(){var t=document.getElementById('sg-time'),d=new Date(t.getAttribute('data-iso'));if(!isNaN(d))t.textContent=d.toLocaleString([],"
          "{weekday:'short',month:'short',day:'numeric',hour:'numeric',minute:'2-digit',timeZoneName:'short'})})()</script>")
    return '<div class="sign">%s</div>%s' % (svg, js)


# ------------------------------------------------------------------ card page
def card_page(card, hist, demo):
    ev = card["event"]
    segs = {}
    for b in card["bouts"]:
        segs.setdefault(b["segment"] or "Card", []).append(b)
    out = ['<div class="wrap"><div class="nav"><a href="index.html">The Spit Bucket</a><span class="src">Updated <span id="upd"></span></span></div>']
    if demo:
        out.append('<div class="alert warn"><b>DEMO DATA.</b> Fictional fighters, numbers and line moves, built to preview the layout.</div>')
    out.append(billboard(ev))
    for seg, bs in segs.items():
        out.append('<h3>%s</h3>' % e(seg))
        for b in bs:
            h = hist.get("bouts", {}).get(b["id"], {}).get("points", [])
            last = h[-1] if h else None
            line = ("%s / %s" % (fmt_ml(last[1]), fmt_ml(last[2]))) if last else "Line not tracked yet"
            out.append('<a class="panel bout" style="%s" href="bout/%s.html"><div class="n blk">%s<div class="small" style="font-weight:400">%s</div></div>'
                       '<div class="mid">%s &middot; %d rds<div style="font-size:16px;color:var(--text);font-weight:700;margin-top:2px">%s</div><div>%d line changes</div></div>'
                       '<div class="n blk" style="text-align:right">%s<div class="small" style="font-weight:400">%s</div></div><div class="go">Open matchup &#8250;</div></a>' % (
                           glow_vars(b["order"] - 1), e(b["id"]), e(b["red"]["name"]), e(b["red"].get("record") or ""), e(b["weight_class"] or "Weight n/a"), b["rounds"], e(line),
                           max(len(h) - 1, 0), e(b["blue"]["name"]), e(b["blue"].get("record") or "")))
    out.append('</div>')
    js = ("<script>document.querySelectorAll('time[data-local]').forEach(function(t){var d=new Date(t.getAttribute('datetime'));"
          "if(!isNaN(d))t.textContent=d.toLocaleString([],{weekday:'short',month:'short',day:'numeric',hour:'numeric',minute:'2-digit',timeZoneName:'short'})});"
          "document.getElementById('upd').textContent=new Date(%s).toLocaleString([],{month:'short',day:'numeric',hour:'numeric',minute:'2-digit'})</script>" % json.dumps(hist.get("updated") or dt.datetime.now(dt.timezone.utc).isoformat()))
    return page("Fight card · The Spit Bucket", "".join(out) + js)


# ------------------------------------------------------------------ bout page
PHOTO_EXT = ("jpg", "jpeg", "png", "webp")


def photo_for(name):
    """Only photos you add yourself to the repo's photos/ folder (file name = fighter name, e.g. charles-oliveira.jpg)."""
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


def side_html(p, corner, bout, news, note):
    col = "red" if corner == "red" else "blue"
    nm = p["name"]
    out = ['<section class="side">']
    rec = p.get("record")
    recs = ("%d-%d-%d UFC" % (rec["w"], rec["l"], rec["d"])) if rec else "No UFC fights on file"
    out.append('<div class="panel"><div class="hdr">%s<div style="min-width:0"><div class="tags"><span class="tag t-%s">%s corner</span></div><div class="blk" style="font-size:25px;line-height:1.15;margin-top:6px">%s</div>'
               '<div class="small">%s%s</div></div></div></div>' % (avatar(nm, corner), col, corner.title(), e(nm), e(recs), (" &middot; listed " + e(bout[corner].get("record") or "")) if bout[corner].get("record") else ""))
    out.append('<div class="alert %s"><b>Weight class.</b> %s</div>' % (note["level"], e(note["text"])))
    t = p["tape"]
    rows = [("Age", t.get("age")), ("Height", t.get("height")), ("Reach", ('%s"' % t["reach"]) if t.get("reach") else None), ("Stance", t.get("stance"))]
    out.append('<div class="panel"><h3>Tale of the tape</h3>%s</div>' % "".join('<div class="row"><span>%s</span><b>%s</b></div>' % (e(a), e(str(b if b is not None else "n/a"))) for a, b in rows))
    if not p["found"]:
        out.append('<div class="panel"><h3>Fight history</h3><p class="small">No UFC fights found for this name in the stats source. Either a UFC debut, or the name is spelled differently there. Style analysis is skipped rather than guessed.</p></div>')
    else:
        r = p.get("rates")
        if r:
            srows = [("Sig. strikes landed / min", F.f1(r["slpm"])), ("Striking accuracy", pc(r["acc"])), ("Sig. strikes absorbed / min", F.f1(r["sapm"])),
                     ("Striking defense", pc(r["def"])), ("Takedowns / 15 min", F.f1(r["td15"])), ("Takedown accuracy", pc(r["tdacc"])),
                     ("Takedown defense", pc(r["tddef"])), ("Submission attempts / 15", F.f1(r["sub15"])), ("Control time share", pc(r["ctrl"])),
                     ("Knockdowns / fight", F.f1(r["kd_pf"], 2))]
            out.append('<div class="panel"><h3>Stats</h3>%s<div class="small" style="margin-top:8px">Computed from %d UFC fights with round data. Source: UFCStats mirror.</div></div>' % (
                "".join('<div class="row"><span>%s</span><b>%s</b></div>' % (e(a), e(b)) for a, b in srows), p["stat_fights"]))
        fin = p["finish"]
        w, l = rec["w"], rec["l"]

        def seg_bar(vals):
            tot = sum(v for v, _ in vals) or 1
            return '<div class="bar">%s</div>' % "".join('<div title="%s" style="flex:%d;background:%s"></div>' % (e(n_), v, c) for (v, n_), c in zip(vals, ("#ff5a4d", "#b9a2ff", "#6aaeff")) if v)
        out.append('<div class="panel"><h3>How he finishes</h3><div class="small" style="margin:6px 0">Wins (%d)</div>%s'
                   '<div class="small" style="margin:6px 0">KO/TKO %d &middot; Submission %d &middot; Decision %d%s</div>'
                   '<div class="small" style="margin:10px 0 6px">Losses (%d): KO/TKO %d &middot; Submission %d &middot; Decision %d</div>'
                   '<div class="row"><span>UFC fights that went the distance</span><b>%s</b></div>%s</div>' % (
                       w, seg_bar([(fin["wins_ko"], "KO/TKO"), (fin["wins_sub"], "Submission"), (fin["wins_dec"], "Decision")]),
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
    out.append('<div class="panel"><h3>In the news, past 7 days</h3><div class="news" style="margin-top:6px">%s</div><div class="src" style="margin-top:8px">Headlines via Google News RSS</div></div>' % (
        items or '<p class="small" style="margin:6px 0 0">No headlines found in the past 7 days, or the news source did not respond this run.</p>'))
    out.append('</section>')
    return "".join(out)


CHART_JS = r"""
(function(){
var box=document.getElementById('chart'),meta=JSON.parse(document.getElementById('chartmeta').textContent);
var data=JSON.parse(document.getElementById('chartdata').textContent);
var RED='#ff5a4d',BLUE='#6aaeff',GRID='#3c3c38',MUTE='#a9a8a0';
function prob(ml){return ml>0?100/(ml+100):-ml/(-ml+100)}
function fm(v){return v>0?'+'+v:''+v}
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function render(){
 var pts=(data.points||[]).map(function(p){return{t:Date.parse(p[0]),r:p[1],b:p[2],s:p[3]}}).filter(function(p){return !isNaN(p.t)});
 var W=Math.max(320,box.clientWidth),H=W<560?300:360,m={l:48,r:16,t:14,b:44},iw=W-m.l-m.r,ih=H-m.t-m.b;
 var start=Date.parse(meta.start),t1=start,t0=start-7*864e5,now=Date.now();
 if(pts.length&&pts[0].t<t0)t0=pts[0].t;
 var dom1=Math.min(t1,Math.max(now,pts.length?pts[pts.length-1].t:now)+2*36e5);
 if(!pts.length){box.innerHTML='<div class="small" style="padding:28px 0;text-align:center">No line recorded yet. Tracking runs every 5 minutes in the 7 days before the fight, and only if a free line source has this bout.</div>';return}
 var all=[];pts.forEach(function(p){all.push(prob(p.r),prob(p.b))});
 var lo=Math.min.apply(null,all),hi=Math.max.apply(null,all),pad=Math.max(.03,(hi-lo)*.2);lo=Math.max(.02,lo-pad);hi=Math.min(.98,hi+pad);
 function X(t){return m.l+(t-t0)/(dom1-t0)*iw}function Y(p){return m.t+(1-(p-lo)/(hi-lo))*ih}
 var s='<svg viewBox="0 0 '+W+' '+H+'" width="100%" role="img" aria-label="Line movement chart, '+esc(meta.red)+' and '+esc(meta.blue)+'">';
 // y gridlines at nice American-odds values
 var cand=[-1000,-600,-400,-300,-250,-200,-175,-150,-130,-115,100,115,130,150,175,200,250,300,400,600,1000],shown=0;
 cand.forEach(function(v){var p=prob(v);if(p>lo&&p<hi){shown++;var y=Y(p);s+='<line x1="'+m.l+'" x2="'+(W-m.r)+'" y1="'+y+'" y2="'+y+'" stroke="'+GRID+'" stroke-width="1"/><text x="'+(m.l-6)+'" y="'+(y+4)+'" text-anchor="end" font-size="11" fill="'+MUTE+'">'+fm(v)+'</text>'}});
 if(shown<2){[lo,hi].forEach(function(p){var v=p>=.5?Math.round(-100*p/(1-p)):Math.round(100*(1-p)/p),y=Y(p);s+='<text x="'+(m.l-6)+'" y="'+(y+4)+'" text-anchor="end" font-size="11" fill="'+MUTE+'">'+fm(v)+'</text>'})}
 // x ticks: each day
 var d0=new Date(t0);d0.setHours(24,0,0,0);
 for(var t=d0.getTime();t<=dom1;t+=864e5){var x=X(t);s+='<line x1="'+x+'" x2="'+x+'" y1="'+m.t+'" y2="'+(m.t+ih)+'" stroke="'+GRID+'" stroke-width="1" stroke-dasharray="2 4"/><text x="'+x+'" y="'+(H-22)+'" text-anchor="middle" font-size="11" fill="'+MUTE+'">'+new Date(t).toLocaleDateString([], {weekday:'short',day:'numeric'})+'</text>'}
 s+='<text x="'+(m.l+iw)+'" y="'+(H-6)+'" text-anchor="end" font-size="11" fill="'+MUTE+'">Fight starts '+esc(new Date(start).toLocaleString([], {weekday:'short',hour:'numeric',minute:'2-digit'}))+'</text>';
 if(now>t0&&now<dom1)s+='<line x1="'+X(now)+'" x2="'+X(now)+'" y1="'+m.t+'" y2="'+(m.t+ih)+'" stroke="'+MUTE+'" stroke-width="1"/><text x="'+(X(now)-4)+'" y="'+(m.t+11)+'" text-anchor="end" font-size="11" fill="'+MUTE+'">now</text>';
 // step-after solid lines, extended to the latest check so the line keeps moving forward
 var tend=Math.min(Math.max(now,pts[pts.length-1].t),dom1);
 function path(k){var d='M'+X(pts[0].t)+' '+Y(prob(pts[0][k]));for(var i=1;i<pts.length;i++){d+=' H'+X(pts[i].t)+' V'+Y(prob(pts[i][k]))}return d+' H'+X(tend)}
 s+='<path d="'+path('r')+'" fill="none" stroke="'+RED+'" stroke-width="2.5" stroke-linejoin="round"/><path d="'+path('b')+'" fill="none" stroke="'+BLUE+'" stroke-width="2.5" stroke-linejoin="round"/>';
 // a dot at every recorded change (the first dot is the opening line)
 pts.forEach(function(p,i){['r','b'].forEach(function(k){var c=k==='r'?RED:BLUE,nm=k==='r'?meta.red:meta.blue;
   var tip=nm+' '+fm(p[k])+' · '+new Date(p.t).toLocaleString([], {month:'short',day:'numeric',hour:'numeric',minute:'2-digit'})+(i?'':' (first reading)')+' · '+p.s;
   s+='<circle cx="'+X(p.t)+'" cy="'+Y(prob(p[k]))+'" r="4.5" fill="#141413" stroke="'+c+'" stroke-width="2.5"><title>'+esc(tip)+'</title></circle>'})});
 s+='</svg>';box.innerHTML=s;
 var l=pts[pts.length-1],f=pts[0];
 document.getElementById('cur').innerHTML='<b>'+esc(meta.red)+' '+fm(l.r)+'</b> &nbsp;/&nbsp; <b>'+esc(meta.blue)+' '+fm(l.b)+'</b>';
 document.getElementById('open').textContent='Opened '+fm(f.r)+' / '+fm(f.b)+' · '+(pts.length-1)+' change'+(pts.length===2?'':'s')+' · source: '+l.s;
}
function stamp(u){document.getElementById('chk').textContent=u?'Tracker last ran '+new Date(u).toLocaleString([], {month:'short',day:'numeric',hour:'numeric',minute:'2-digit'}):''}
function pull(){
 if(!meta.live)return;
 fetch(meta.live+'?t='+Date.now(),{cache:'no-store'}).then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(j){
  var b=j.bouts&&j.bouts[meta.id];if(b){data=b;}stamp(j.updated);render()}).catch(function(){});
}
render();stamp(meta.updated);pull();setInterval(pull,300000);window.addEventListener('resize',render);
})();
"""


def hdr_glow(i):
    v = glow_vars(i)
    return "%s;border-color:rgba(var(--c),.7);box-shadow:0 0 18px rgba(var(--c),.45),0 0 46px rgba(var(--c),.2)" % v


def bout_page(card, bout, hist, fighters, news, demo):
    ev = card["event"]
    red = fighters[bout["red"]["name"]]
    blue = fighters[bout["blue"]["name"]]
    rn = F.weight_note(red, bout["weight_class"])
    bn = F.weight_note(blue, bout["weight_class"])
    ed = dt.date.fromisoformat(ev["date"])
    keys = F.matchup(red, blue, ed)
    h = hist.get("bouts", {}).get(bout["id"], {"points": []})
    meta = {"id": bout["id"], "red": bout["red"]["name"], "blue": bout["blue"]["name"], "start": ev["start"], "live": LIVE_URL, "updated": hist.get("updated")}
    tags = ['<span class="tag t-red">%s</span>' % e(bout["segment"] or "Card"), '<span class="tag">%s &middot; %d rounds</span>' % (e(bout["weight_class"] or "Weight n/a"), bout["rounds"])]
    if rn["outside"]:
        tags.append('<span class="tag t-amber">%s outside normal weight</span>' % e(bout["red"]["name"].split()[-1]))
    if bn["outside"]:
        tags.append('<span class="tag t-amber">%s outside normal weight</span>' % e(bout["blue"]["name"].split()[-1]))
    out = ['<div class="wrap"><div class="nav"><a href="../card.html">Back to the card</a><a href="../index.html">The Spit Bucket</a></div>']
    if demo:
        out.append('<div class="alert warn"><b>DEMO DATA.</b> Fictional fighters, numbers and line moves.</div>')
    out.append('<div class="panel" style="%s"><div class="tags">%s</div><div style="display:flex;flex-wrap:wrap;justify-content:space-between;gap:10px;margin-top:10px">'
               '<div class="blk" style="font-size:clamp(24px,5.2vw,42px);line-height:1.1;color:var(--red)">%s</div><div class="blk" style="font-size:clamp(24px,5.2vw,42px);line-height:1.1;color:var(--blue);text-align:right">%s</div></div>'
               '<div class="small" style="margin-top:6px">%s</div></div>' % (hdr_glow(bout["order"] - 1), "".join(tags), e(bout["red"]["name"]), e(bout["blue"]["name"]), when_label(ev["start"])))
    out.append('<div class="panel" style="display:flex;flex-direction:column;gap:10px"><div style="display:flex;flex-wrap:wrap;justify-content:space-between;gap:8px"><h2 class="disp">Line movement</h2><span class="src" id="chk"></span></div>'
               '<div id="cur" style="font-size:18px"></div><div class="legend"><span><i class="dot" style="background:var(--red)"></i>%s</span><span><i class="dot" style="background:var(--blue)"></i>%s</span>'
               '<span class="small" id="open"></span></div><div class="chartbox" id="chart"></div>'
               '<div class="small">Moneyline, American odds. A dot marks each moment the line changed; the line steps to the new price and carries forward until the next change. Hover or tap a dot for its time. '
               'Checked every 5 minutes in the 7 days before the fight (GitHub may delay scheduled runs, so a gap is not always a quiet market). Not betting advice.</div></div>' % (e(bout["red"]["name"]), e(bout["blue"]["name"])))
    out.append('<div class="cols">%s%s</div>' % (side_html(red, "red", bout, news.get(bout["red"]["name"], []), rn), side_html(blue, "blue", bout, news.get(bout["blue"]["name"], []), bn)))
    kh = "".join('<div class="row" style="display:block"><b style="display:block;text-align:left">%s</b><span style="color:var(--text)">%s</span></div>' % (e(a), e(b)) for a, b in keys)
    out.append('<div class="panel"><h2 class="disp">How the styles play into this fight</h2>%s<div class="small" style="margin-top:8px">Generated by fixed rules from the numbers above; it spots matchups, it does not predict winners.</div></div>' % (
        kh or '<p class="small">Not enough stat history on one or both fighters to compare styles.</p>'))
    out.append('</div>')
    head_data = ('<script id="chartmeta" type="application/json">%s</script><script id="chartdata" type="application/json">%s</script>' % (
        json.dumps(meta).replace("</", "<\\/"), json.dumps(h).replace("</", "<\\/")))
    tz = ("<script>document.querySelectorAll('time[data-local]').forEach(function(t){var d=new Date(t.getAttribute('datetime'));"
          "if(!isNaN(d))t.textContent=d.toLocaleString([],{weekday:'short',month:'short',day:'numeric',hour:'numeric',minute:'2-digit',timeZoneName:'short'})})</script>")
    return page("%s vs %s · The Spit Bucket" % (bout["red"]["name"], bout["blue"]["name"]), "".join(out) + head_data + tz + "<script>" + CHART_JS + "</script>", root="../")


def main():
    card = load_json(DATA / "card.json")
    fighters = (load_json(DATA / "fighters.json") or {}).get("fighters", {})
    hist = load_json(DATA / "history.json", {"bouts": {}})
    news = load_json(DATA / "news.json", {})
    demo = bool(card and card["event"].get("source") == "demo")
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
    if not card:
        (SITE / "card.html").write_text(page("Fight card", '<div class="wrap"><div class="panel"><h2>No card yet</h2><p>No upcoming card was found. See README: fill in card_override.json.</p></div></div>'), encoding="utf-8")
        return
    (SITE / "card.html").write_text(card_page(card, hist, demo), encoding="utf-8")
    n = 0
    for b in card["bouts"]:
        if b["red"]["name"] not in fighters or b["blue"]["name"] not in fighters:
            print("  skip %s: no fighter profile (run fighters.py)" % b["id"])
            continue
        (SITE / "bout" / (b["id"] + ".html")).write_text(bout_page(card, b, hist, fighters, news, demo), encoding="utf-8")
        n += 1
    print("built cover, card and %d bout pages -> %s" % (n, SITE))


if __name__ == "__main__":
    main()
