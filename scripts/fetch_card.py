#!/usr/bin/env python3
"""Find the next UFC card and write data/card.json.

Order of sources:
  1. card_override.json (you type the card by hand; always wins if "enabled": true)
  2. ESPN's unofficial scoreboard JSON (shape is NOT guaranteed; parsed defensively)
  3. SB_DEMO=1 -> data/demo/card.json (fictional fighters, for testing the site)

If every source fails, the previous data/card.json is left untouched and the script exits 0,
so one bad run never blanks the site.
"""
import datetime as dt
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import DATA, ROOT, bout_id, get_json, iso, load_json, now_utc, parse_iso, save_json  # noqa: E402

ESPN = "https://site.api.espn.com/apis/site/v2/sports/mma/ufc/scoreboard?dates=%s-%s"


def dig(o, *path, default=None):
    for p in path:
        if isinstance(o, dict):
            o = o.get(p)
        elif isinstance(o, list) and isinstance(p, int) and -len(o) <= p < len(o):
            o = o[p]
        else:
            return default
        if o is None:
            return default
    return o


def seg_for(i):
    """Position-based guess (i = 0 for the main event): top 5 = main card, next 4 = prelims, rest = early prelims.
    This is a guess; set "segment" per bout in card_override.json to be exact."""
    return "Main card" if i < 5 else ("Prelims" if i < 9 else "Early prelims")


def venue_text(ev):
    v = dig(ev, "venues", 0) or dig(ev, "competitions", 0, "venue") or {}
    name = v.get("fullName")
    addr = v.get("address") or {}
    place = ", ".join(x for x in (addr.get("city"), addr.get("state") or addr.get("country")) if x)
    if name and place and place.lower() not in name.lower():
        return "%s, %s" % (name, place)
    return name or place or None


def parse_espn(js):
    now = now_utc()
    best = None
    for ev in js.get("events", []):
        d = parse_iso(ev.get("date"))
        if not d or d < now - dt.timedelta(hours=18):
            continue
        if best is None or d < best[0]:
            best = (d, ev)
    if not best:
        return None
    d, ev = best
    comps = ev.get("competitions") or []
    bouts = []
    n = len(comps)
    # ESPN lists the main event first in most payloads; sort by start time descending as a fallback is unsafe,
    # so keep the source order and number from the top.
    for i, c in enumerate(comps):
        cs = c.get("competitors") or []
        if len(cs) != 2:
            continue
        names = [dig(x, "athlete", "displayName") or dig(x, "athlete", "fullName") for x in cs]
        if not all(names):
            continue
        recs = [dig(x, "records", 0, "summary") for x in cs]
        wc = dig(c, "type", "text") or dig(c, "type", "abbreviation") or ""
        bouts.append({
            "id": bout_id(names[0], names[1]),
            "order": i + 1,
            "weight_class": wc.strip(),
            "rounds": 5 if (i == 0 or "title" in wc.lower()) else 3,
            "start": c.get("date") or c.get("startDate"),
            "segment": None,
            "red": {"name": names[0], "record": recs[0]},
            "blue": {"name": names[1], "record": recs[1]},
        })
    if not bouts:
        return None
    for i, b in enumerate(bouts):
        b["segment"] = seg_for(i)
    return {"event": {"name": ev.get("name") or ev.get("shortName"), "date": iso(d)[:10], "start": iso(d),
                      "venue": venue_text(ev),
                      "source": "ESPN (unofficial)"}, "bouts": bouts}


def from_override(o):
    bouts = []
    for i, b in enumerate(o["bouts"]):
        bouts.append({"id": bout_id(b["red"], b["blue"]), "order": i + 1,
                      "weight_class": b.get("weight_class", ""), "rounds": b.get("rounds", 3),
                      "start": b.get("start"), "segment": b.get("segment") or seg_for(i),
                      "red": {"name": b["red"], "record": b.get("red_record")},
                      "blue": {"name": b["blue"], "record": b.get("blue_record")}})
    e = o["event"]
    start = e.get("start") or (e["date"] + "T00:00:00Z")
    return {"event": {"name": e["name"], "date": e["date"], "start": start, "venue": e.get("venue"),
                      "source": "card_override.json"}, "bouts": bouts}


def main():
    out = DATA / "card.json"
    if os.environ.get("SB_DEMO") == "1":
        demo = load_json(DATA / "demo" / "card.json")
        save_json(out, demo)
        print("demo card written")
        return
    o = load_json(ROOT / "card_override.json")
    if o and o.get("enabled"):
        save_json(out, from_override(o))
        print("card from card_override.json")
        return
    today = now_utc().date()
    end = today + dt.timedelta(days=45)
    try:
        js = get_json(ESPN % (today.strftime("%Y%m%d"), end.strftime("%Y%m%d")))
        card = parse_espn(js)
        if card:
            save_json(out, card)
            print("card from ESPN: %s, %d bouts" % (card["event"]["name"], len(card["bouts"])))
            return
        print("ESPN answered but no upcoming card was found in it")
    except Exception as e:
        print("ESPN failed:", e)
    if out.exists():
        print("keeping previous data/card.json")
    else:
        print("NO CARD. Fill in card_override.json (see README) and set enabled to true.")


if __name__ == "__main__":
    main()
