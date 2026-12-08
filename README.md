# The Spit Bucket

Free fight-week briefing: cover page, fight card, and a two-column page per bout with stats, news, weight-class notes,
style analysis and a live betting-line chart. Python standard library only. No paid services.

## Setup (about 10 minutes)
1. Create a free account at github.com, then click **New repository**. Name it `the-spit-bucket`, set it to **Public**, click Create.
2. On the new repo page click **uploading an existing file**, drag in everything from this folder (including the hidden `.github` folder), click **Commit changes**.
3. **Settings > Pages > Build and deployment > Source = GitHub Actions.**
4. **Actions** tab > click "I understand my workflows" if asked. Open **Build and deploy site** > **Run workflow**. Wait for green. Your site URL appears under Settings > Pages.
5. Open **Update betting lines** > **Run workflow** once. This creates the `data` branch the chart reads.
6. Optional line source: free key at the-odds-api.com, then Settings > Secrets and variables > Actions > New secret named `ODDS_API_KEY`.
7. Nothing found? Open the run log. If no card appears, set `"enabled": true` in `card_override.json` and type the card by hand.

## Honest limits
- Not tested on a real GitHub runner. ESPN's feed is unofficial; whether it carries UFC odds is unconfirmed. If no source has a bout, the chart says so.
- Scheduled runs every 5 minutes are best-effort; GitHub can delay or skip them.
- The Odds API free plan (500 credits/month) is throttled to about one call per 90 minutes.
- Stats cover UFC fights only. Style text is rule-based, not opinion.
- Preview with fake data: `SB_DEMO=1 python scripts/fetch_card.py && python scripts/make_demo.py && python scripts/make_site.py`, then open `site/index.html`.

## Photos, phone install
- Fighter photos: put your own image files in `photos/`, named like `charles-oliveira.jpg`. Fighters without one show a silhouette.
- Phone install: a button at the bottom of every page. Android/Chrome shows the install prompt; iPhone shows the Safari steps (Share > Add to Home Screen).
