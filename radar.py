#!/usr/bin/env python3
"""
radar.py — daily internship radar that publishes itself as a web page.

Runs on a schedule (GitHub Actions), queries a search API, scores each hit
against a fixed profile, and writes docs/index.html. GitHub Pages serves it,
so you open one URL each morning instead of receiving a message.

    python3 radar.py            # real run, needs SERPER_API_KEY in the environment
    python3 radar.py --demo     # renders sample data, no network, no key

Why a search API rather than LinkedIn: LinkedIn has no public search endpoint.
Scraping it breaks within days and risks the account. A search API querying
site:linkedin.com/posts is the only route that keeps working.
"""

import argparse
import datetime
import html
import json
import os
import re
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.join(HERE, "docs")
SEEN = os.path.join(HERE, "seen.json")

# ---------------------------------------------------------------- what to search
QUERIES = [
    'site:linkedin.com/posts internship aerodynamics 2027',
    'site:linkedin.com/posts "CFD intern" 2027',
    'site:linkedin.com/posts internship UAV drone 2027',
    'site:linkedin.com/posts internship "space" propulsion 2027',
    'site:linkedin.com/posts "additive manufacturing" internship 2027',
    'aerospace internship summer 2027 apply students',
    'CFD research internship 2027 undergraduate apply',
    'UAV design internship 2027 apply',
]

# ---------------------------------------------------------------- scoring words
TOPIC = {
    'aerodynamic': 10, 'cfd': 10, 'computational fluid': 10, 'aeroelastic': 8,
    'uav': 8, 'drone': 8, 'spacecraft': 8, 'satellite': 7, 'rocket': 7,
    'propulsion': 7, 'launch vehicle': 7, 'additive manufacturing': 7,
    '3d print': 6, 'morphing': 6, 'flight dynamics': 6, 'gnc': 6,
    'turbulence': 6, 'meshing': 5, 'ansys': 5, 'openfoam': 6, 'structures': 5,
}
OPEN_TO_ALL = ['second year', '2nd year', 'any year', 'all years', 'pre-final',
               'prefinal', 'sophomore', 'undergraduate students', 'students of all']
RESTRICTED = ['final year', 'final-year', 'penultimate', 'm2 ', 'master', 'phd',
              'us citizen', 'permanent resident', 'must be authorized']
FUNDED = ['stipend', 'paid internship', 'funded', 'scholarship', 'salary',
          'allowance', 'remuneration', 'travel covered', 'accommodation']
FEECHARGE = ['registration fee', 'training fee', 'certificate fee', 'pay to',
             'programme fee', 'course fee']
RED_FLAGS = ['whatsapp', 'gmail.com', '@yahoo', '@outlook', 'dm for details',
             'limited seats', 'fees']


def score(item):
    """0-100. Transparent and deliberately blunt: topic 40, eligibility 25,
    funding 15, recency 10, legitimacy 10."""
    text = (item.get('title', '') + ' ' + item.get('snippet', '')).lower()
    s = 0
    reasons = []

    topic = min(40, sum(w for k, w in TOPIC.items() if k in text))
    s += topic
    if topic >= 20:
        reasons.append('strong topic match')

    if any(k in text for k in OPEN_TO_ALL):
        s += 25
        reasons.append('open to early-year students')
    elif any(k in text for k in RESTRICTED):
        s += 4
        reasons.append('year or nationality restricted')
    else:
        s += 14                      # silent either way; neither reward nor punish

    if any(k in text for k in FEECHARGE):
        s -= 10
        reasons.append('charges a fee')
    elif any(k in text for k in FUNDED):
        s += 15
        reasons.append('paid or funded')
    else:
        s += 6

    d = item.get('date') or ''
    if d:
        try:
            when = datetime.date.fromisoformat(d[:10])
            age = (datetime.date.today() - when).days
            s += 10 if age <= 7 else (7 if age <= 21 else (3 if age <= 60 else 0))
            if age <= 7:
                reasons.append('posted this week')
        except ValueError:
            s += 4
    else:
        s += 4

    if any(k in text for k in RED_FLAGS):
        s -= 12
        reasons.append('looks like a paid programme')
    else:
        s += 10

    return max(0, min(100, s)), reasons


def fetch(query, key):
    """Serper.dev — Google results as JSON. Returns a list of dicts."""
    req = urllib.request.Request(
        'https://google.serper.dev/search',
        data=json.dumps({'q': query, 'num': 20, 'tbs': 'qdr:m'}).encode(),
        headers={'X-API-KEY': key, 'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.loads(r.read().decode())
    out = []
    for o in data.get('organic', []):
        out.append({'title': o.get('title', ''), 'link': o.get('link', ''),
                    'snippet': o.get('snippet', ''), 'date': o.get('date', '')})
    return out


DEMO = [
    {'title': "We're hiring: CFD and Aerodynamics Intern, Summer 2027",
     'link': 'https://www.linkedin.com/posts/example-1',
     'snippet': 'Year-long placement working on motorsport and automotive programmes. '
                'Interviews by January. Stipend provided.',
     'date': datetime.date.today().isoformat()},
    {'title': 'Summer internship 2027 — aerothermodynamics and CFD',
     'link': 'https://www.linkedin.com/posts/example-2',
     'snippet': 'Space and defence projects. Open to undergraduate students of all years. '
                'Send CV to positions@example.co.uk by 4 January 2027.',
     'date': (datetime.date.today() - datetime.timedelta(days=3)).isoformat()},
    {'title': 'Aerospace internship programme 2027 — 30-day certificate',
     'link': 'https://www.linkedin.com/posts/example-3',
     'snippet': 'Registration fee applies. WhatsApp 98xxxx for details. Limited seats.',
     'date': datetime.date.today().isoformat()},
]


def render(items, generated):
    cards = []
    for it in items:
        cls = '' if it['score'] >= 80 else ('mid' if it['score'] >= 60 else 'low')
        reasons = ' · '.join(it['reasons']) or 'no strong signal'
        cards.append(f'''
      <article class="it" data-score="{it['score']}" data-text="{html.escape((it['title']+' '+it['snippet']).lower())}">
        <div class="sc {cls}">{it['score']}</div>
        <div class="body">
          <a class="t" href="{html.escape(it['link'])}" target="_blank" rel="noopener">{html.escape(it['title'][:150])}</a>
          <p class="sn">{html.escape(it['snippet'][:260])}</p>
          <p class="rs">{html.escape(reasons)}</p>
        </div>
      </article>''')

    return f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Opportunity radar — {generated}</title>
<style>
:root{{--bg:#0b0f14;--s:#111821;--line:#1e2a36;--ink:#e8eef5;--dim:#8fa3b8;
--amber:#e0a33e;--sage:#4fb286;--rust:#d1683f}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);
font:15px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif}}
.wrap{{max-width:840px;margin:0 auto;padding:24px 16px 70px}}
h1{{font-size:24px;margin:0 0 3px}}.sub{{color:var(--dim);font-size:12.5px;margin-bottom:16px}}
.bar{{display:flex;gap:8px;margin-bottom:16px;flex-wrap:wrap}}
input{{flex:1;min-width:180px;background:var(--s);border:1px solid var(--line);
color:var(--ink);border-radius:7px;padding:11px 13px;font-size:15px}}
button{{background:var(--s);border:1px solid var(--line);color:var(--dim);
border-radius:7px;padding:11px 14px;font-size:13px;cursor:pointer;min-height:44px}}
button.on{{color:var(--amber);border-color:var(--amber)}}
.it{{display:flex;gap:13px;background:var(--s);border:1px solid var(--line);
border-radius:9px;padding:13px 15px;margin-bottom:10px}}
.sc{{font-family:ui-monospace,monospace;font-size:18px;min-width:40px;text-align:right;
color:var(--sage);flex:none}}.sc.mid{{color:var(--amber)}}.sc.low{{color:var(--rust)}}
.body{{flex:1;min-width:0}}
.t{{color:#7fb2e5;text-decoration:none;font-weight:600;font-size:14.5px;display:block}}
.t:hover{{text-decoration:underline}}
.sn{{font-size:12.8px;color:#c3cedb;margin:5px 0 0}}
.rs{{font-size:11.5px;color:var(--dim);margin:6px 0 0;font-family:ui-monospace,monospace}}
footer{{margin-top:24px;font-size:11.5px;color:var(--dim);border-top:1px solid var(--line);
padding-top:12px}}code{{font-family:ui-monospace,monospace;font-size:11.5px}}
</style></head><body><div class="wrap">
<h1>Opportunity radar</h1>
<div class="sub">{generated} · {len(items)} scored, best first · rebuilt automatically each morning</div>
<div class="bar">
  <input id="q" type="search" placeholder="Filter by word — CFD, UAV, space, additive…" aria-label="filter">
  <button class="on" data-min="0">All</button>
  <button data-min="70">70+</button>
  <button data-min="80">80+</button>
</div>
<div id="list">{''.join(cards)}</div>
<footer>Scored on topic fit 40 · open to early-year students 25 · paid or funded 15 ·
recency 10 · source legitimacy 10. Always open the original posting before applying —
this page ranks leads, it does not verify them.</footer>
</div>
<script>
var q=document.getElementById('q'), btns=document.querySelectorAll('.bar button'),
    items=[].slice.call(document.querySelectorAll('.it')), min=0;
function apply(){{
  var t=(q.value||'').toLowerCase();
  items.forEach(function(el){{
    var ok = Number(el.dataset.score) >= min && (!t || el.dataset.text.indexOf(t) > -1);
    el.style.display = ok ? '' : 'none';
  }});
}}
q.addEventListener('input', apply);
btns.forEach(function(b){{ b.addEventListener('click', function(){{
  btns.forEach(function(x){{ x.classList.remove('on'); }}); b.classList.add('on');
  min = Number(b.dataset.min); apply();
}}); }});
</script></body></html>'''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--demo', action='store_true', help='render sample data, no network')
    args = ap.parse_args()

    generated = datetime.date.today().strftime('%d %B %Y')
    if args.demo:
        raw = DEMO
    else:
        key = os.environ.get('SERPER_API_KEY')
        if not key:
            sys.exit('SERPER_API_KEY is not set. Use --demo to test the renderer.')
        raw = []
        for q in QUERIES:
            try:
                raw += fetch(q, key)
            except Exception as exc:                     # one bad query must not kill the run
                print('query failed:', q, exc, file=sys.stderr)

    seen = {}
    if os.path.exists(SEEN):
        try:
            seen = json.load(open(SEEN))
        except json.JSONDecodeError:
            seen = {}

    by_link, scored = {}, []
    for it in raw:
        link = it.get('link', '')
        if not link or link in by_link:
            continue
        s, reasons = score(it)
        by_link[link] = True
        scored.append({'title': it['title'], 'link': link, 'snippet': it.get('snippet', ''),
                       'date': it.get('date', ''), 'score': s, 'reasons': reasons,
                       'new': link not in seen})

    scored.sort(key=lambda x: -x['score'])
    top = scored[:20]                                     # keep the page short

    os.makedirs(DOCS, exist_ok=True)
    with open(os.path.join(DOCS, 'index.html'), 'w', encoding='utf-8') as fh:
        fh.write(render(top, generated))
    with open(os.path.join(DOCS, 'data.json'), 'w', encoding='utf-8') as fh:
        json.dump(top, fh, indent=1)

    today = datetime.date.today().isoformat()
    for it in scored:
        seen[it['link']] = today
    cutoff = datetime.date.today() - datetime.timedelta(days=120)   # forget old links
    seen = {k: v for k, v in seen.items() if v >= cutoff.isoformat()}
    json.dump(seen, open(SEEN, 'w'), indent=1)

    print('scored %d unique results, kept %d, %d new'
          % (len(scored), len(top), sum(1 for i in top if i['new'])))


if __name__ == '__main__':
    main()
