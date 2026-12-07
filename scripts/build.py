name: Build and deploy site
on:
  schedule:
    - cron: "17 */6 * * *"
  push:
    branches: [main]
  workflow_dispatch:
permissions:
  contents: read
  pages: write
  id-token: write
concurrency:
  group: pages
  cancel-in-progress: true
jobs:
  build:
    runs-on: ubuntu-latest
    timeout-minutes: 15
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: "3.12" }
      - name: Pull latest tracked lines
        run: |
          if git fetch origin data --depth=1 2>/dev/null; then
            git show origin/data:history.json > /tmp/history.json 2>/dev/null && cp /tmp/history.json data/history.json || true
          fi
      - name: Card, fighters, news, build
        run: |
          python scripts/fetch_card.py
          python scripts/fighters.py
          python scripts/news.py
          python scripts/build.py
      - uses: actions/upload-pages-artifact@v3
        with: { path: site }
  deploy:
    needs: build
    runs-on: ubuntu-latest
    environment: { name: github-pages, url: "${{ steps.d.outputs.page_url }}" }
    steps:
      - id: d
        uses: actions/deploy-pages@v4
