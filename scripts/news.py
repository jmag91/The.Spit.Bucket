#!/usr/bin/env python3
"""Fighter news from the past 7 days via Google News RSS (free, no key; reachability from Actions unverified).

Writes data/news.json {"<fighter name>": [{"title","source","url","date"}...]}.
Headlines only: we link out and never copy article text.
"""
import datetime as dt
import email.utils
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import DATA, get, load_json, norm, now_utc, save_json  # noqa: E402

RSS = "https://news.google.com/rss/search?q=%s&hl=en-US&gl=US&ceid=US:en"


def fetch(name, days=7, keep=6):
    q = quote('"%s" UFC when:%dd' % (name, days))
    st, body = get(RSS % q, accept="application/rss+xml", timeout=20)
    if st != 200:
        raise RuntimeError("HTTP %s" % st)
    root = ET.fromstring(body)
    cutoff = now_utc() - dt.timedelta(days=days)
    last = norm(name).split()[-1]
    items, seen = [], set()
    for it in root.iter("item"):
        title = (it.findtext("title") or "").strip()
        link = (it.findtext("link") or "").strip()
        if not title or not link.startswith("http") or last not in norm(title):
            continue  # headline must actually mention the fighter
        try:
            d = email.utils.parsedate_to_datetime(it.findtext("pubDate"))
            if d.tzinfo is None:
                d = d.replace(tzinfo=dt.timezone.utc)
        except Exception:
            continue
        if d < cutoff:
            continue
        src = (it.findtext("source") or "").strip()
        title = re.sub(r"\s+-\s+" + re.escape(src) + r"$", "", title) if src else title
        k = norm(title)[:60]
        if k in seen:
            continue
        seen.add(k)
        items.append({"title": title, "source": src, "url": link, "date": d.astimezone(dt.timezone.utc).strftime("%Y-%m-%d")})
    items.sort(key=lambda x: x["date"], reverse=True)
    return items[:keep]


def main():
    card = load_json(DATA / "card.json")
    if not card:
        sys.exit("no card.json")
    old = load_json(DATA / "news.json", {})
    out = {}
    for b in card["bouts"]:
        for side in ("red", "blue"):
            n = b[side]["name"]
            try:
                out[n] = fetch(n)
                print("  %-24s %d headlines" % (n, len(out[n])))
            except Exception as e:
                out[n] = old.get(n, [])
                print("  %-24s failed (%s), kept %d old" % (n, e, len(out[n])))
    save_json(DATA / "news.json", out)


if __name__ == "__main__":
    main()
