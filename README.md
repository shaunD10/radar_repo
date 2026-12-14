# Opportunity radar

A page that rebuilds itself every morning at 07:00 IST with the aerospace and
space internships worth your time, ranked against a fixed profile.

Open the published URL each morning. Nothing else to do.

## What it does

1. Runs eight search queries against Serper (Google results as JSON).
2. Scores every hit 0–100: topic fit 40, open to early-year students 25, paid
   or funded 15, recency 10, source legitimacy 10. Penalises fee-charging
   "certificate programmes" and US-citizen-only roles.
3. Writes `docs/index.html` — a filterable list, best first — plus `docs/data.json`.
4. Remembers links it has already shown in `seen.json`, so it can mark new ones.
5. GitHub Pages serves `docs/`.

## Setup, once (about fifteen minutes)

1. Create a **public** repo called `opportunity-radar`.
2. Upload these files, keeping the folder structure:
   `radar.py`, `README.md`, `.github/workflows/daily.yml`, and an empty `docs/` folder.
3. Get a free Serper key at serper.dev — 2,500 credits, no card.
4. Repo → **Settings → Secrets and variables → Actions → New repository secret**.
   Name it `SERPER_API_KEY`, paste the key.
5. Repo → **Settings → Pages → Source: Deploy from a branch → Branch: main → folder: /docs**.
6. Repo → **Actions** tab → *Daily opportunity radar* → **Run workflow** to test it now.

Your page: `https://<your-username>.github.io/opportunity-radar/`

## Changing what it looks for

- **Queries**: the `QUERIES` list at the top of `radar.py`.
- **Scoring**: the `TOPIC`, `OPEN_TO_ALL`, `RESTRICTED`, `FUNDED`, `FEECHARGE`
  and `RED_FLAGS` word lists. Add a word, it changes the ranking immediately.
- **Schedule**: the `cron:` line in `.github/workflows/daily.yml`. It is in UTC —
  07:00 IST is `30 1 * * *`.

## Testing without spending credits

```
python3 radar.py --demo
```

Renders the page from three sample results. No network, no key.

## Honest limits

- This ranks **leads**, not verified vacancies. Open the original posting before
  applying, and never pay a fee to start an internship.
- LinkedIn has no public search API. Everything here comes from Google's index
  of public posts plus ordinary web results, which is why some good roles will
  be missed.
- A free Serper tier is 2,500 credits. Eight queries a day is about 240 a month.
