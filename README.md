# Shaunak's site

Two pages, one repo, one URL.

| Page | File | What it is |
|---|---|---|
| **Research hub** | `docs/index.html` | The big reference: 104 professors, funded routes, Artemis track, DRS plan, cold-mail templates, resources. Hand-edited, changes rarely. |
| **Opportunity radar** | `docs/radar.html` | Rebuilt every morning at 07:00 IST by a GitHub Action. Scored, filterable, always current. |
| **Programme tracker** | `docs/programmes.html` | Institute-run summer research programmes (UTRIP, Aalto AScI, KAUST VSRP, SIPGA…) with live deadline countdowns and a funding filter. Hand-edited. |

Three pages, one nav bar, one URL. They link to each other through the top nav.

**The radar page ships empty on purpose.** It shows a "no results yet" state until the scheduled
job runs successfully — placeholder listings with invented links are worse than a blank page.

Live at: `https://<username>.github.io/<repo>/`

---

## How the radar works

1. Runs 19 search queries (CFD, design, automation, UAV, space, astronomy, manufacturing) against Serper.
2. Scores every hit 0–100: topic fit 40, open to early-year students 25, paid or funded 15,
   recency 10, source legitimacy 10. Penalises fee-charging "certificate programmes" and
   US-citizen-only roles.
3. Tags each hit with a **source** (Company, Institute / lab, Club / society, LinkedIn post,
   Aggregator) and one or more **domains** (CFD & fluids, Design & CAD, Simulation, Automation,
   UAV & drones, Space & aerospace, Astronomy, Manufacturing, Structures).
4. Writes `docs/radar.html`, remembers what it has shown in `seen.json`.

On the page you can filter by score, source, domain, and a free-text box, all at once.

## Setup, once

1. Public repo. Upload `radar.py`, `README.md`, `seen.json`, and the `docs/` folder.
2. Create `.github/workflows/daily.yml` by hand — **Add file → Create new file**, and type
   `.github/workflows/daily.yml` as the name. The web uploader silently drops dot-folders.
3. Free Serper key at serper.dev → **Settings → Secrets and variables → Actions** → new secret
   `SERPER_API_KEY`.
4. **Settings → Pages** → Source: *Deploy from a branch* → Branch **main**, folder **/docs**.
5. **Actions** tab → *Daily opportunity radar* → **Run workflow** to test now.

## Watching specific accounts

`WATCHLIST` near the top of `radar.py` holds LinkedIn account names that post opportunity
round-ups — Scholarships Corner, Fellowship Guide, Glorno Scholarships at present. Each name
generates two extra queries and every hit is tagged **Watchlist**, which has its own filter
button on the page. Add a name, it runs tomorrow.

## Changing what it looks for

Everything is a list near the top of `radar.py`:

- `QUERIES` — the searches. Add a line, it runs tomorrow.
- `DOMAINS` — tag names and the words that earn them. Add `'Propulsion': ['nozzle','turbopump']`
  and results start carrying that tag.
- `TOPIC_WORDS` — what scores. Same idea.
- `INSTITUTES`, `CLUBS`, `AGGREGATORS` — how a link gets classified as a source.
- `OPEN_TO_ALL`, `RESTRICTED`, `FUNDED`, `FEECHARGE`, `RED_FLAGS` — the eligibility and
  legitimacy rules.

Test without spending credits:

```
python3 radar.py --demo
```

## Adding a programme

Open `docs/programmes.html` and copy one `<article class="card prog">` block. Change the text,
the `data-region`, `data-cost` and `data-dl` attributes, and the deadline in
`<div class="dl" data-iso="2027-01-31">`. The countdown and the open/closed chip are computed in
the browser from `data-iso`, so nothing else needs updating.

## Adding another page

Create `docs/notes.html`, and copy the `<nav class="top">` block from `radar.html` into it,
adding a link to the new file. That nav is the only thing tying the pages together — there is
no framework, no build step, nothing to break.

## The research hub page

`docs/index.html` is a single self-contained file, pre-rendered so it works with JavaScript
switched off. To update it, edit the file directly — the data sits in a `window.__DATA__` block
near the top — or ask for a regenerated copy.

## Honest limits

- Ranks **leads**, not verified vacancies. Open the original posting before applying.
- Never pay a fee to start an internship.
- LinkedIn has no public search API, so everything comes from Google's index of public posts.
  Some good roles will be missed.
- Eighteen queries a day is roughly 540 Serper credits a month against a 2,500 free tier.
