# The Spit Bucket

Free UFC fight-week briefing and betting-line tracker. Fan-made; no affiliation with any promotion or sportsbook. Not betting advice.

## Pages
- **Cover** - enter the site.
- **Contents** - the card, with a glowing button per fight and a "since your last visit" line-move banner.
- **Fight pages** (one per bout, book style: use the Previous/Next buttons, arrow keys or swipe) - market tiles, things to check, live line chart, prices by source, price check (stake, EV, quarter-Kelly), head to head, both fighters, style matchup, your pick.
- **My picks** - tracker and parlay builder (saved in your browser only).
- **Past cards** - opening vs closing lines and results.

## Setup (once)
1. Repo must be **public** (the live chart reads the `data` branch).
2. Settings > Pages > Source: **GitHub Actions**.
3. Actions tab > run **Update betting lines** once, then **Build and deploy site**.

## Optional
- **More books:** add a free key from the-odds-api.com as a repository secret named `ODDS_API_KEY` (Settings > Secrets and variables > Actions). It fills the multi-book table; it is throttled to about every 90 minutes to stay in the free quota.
- **Photos:** put `photos/<fighter-name-with-dashes>.jpg` (png/webp work too), e.g. `photos/jon-jones.jpg`. Use only images you have rights to.
- **Card override:** edit `card_override.json`, set `"enabled": true`, if the automatic card is wrong.
- **Manual info** (weigh-ins, method/round odds, extra flags): create `data/manual.json` keyed by bout id (shown in each fight page's address, `bout/<id>.html`):
```json
{ "<bout-id>": {
    "weigh_in": {"red": "155.5 lb", "blue": "155 lb"},
    "method_odds": {"Red by KO/TKO": "+250"},
    "round_odds": {"Over 2.5": "-120"},
    "flags": [{"level": "amber", "tag": "Camp", "text": "Short notice replacement"}] } }
```

## Do not upload
The `data/` folder in a downloaded zip holds nothing you need. The workflows create it. Never upload demo files.

## Honest limits
Free sources can lack UFC lines; the tracker log prints `lines found for X/10 bouts`. Method/round markets and weigh-ins have no free feed. Cardio, schedule and news flags are rough, rule-based guides.

Demo preview: `SB_DEMO=1 python scripts/fetch_card.py && python scripts/make_demo.py && python scripts/make_site.py`
