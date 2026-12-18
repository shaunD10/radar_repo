#!/usr/bin/env python3
"""
radar.py — builds docs/radar.html: opportunities scored against a fixed profile,
filterable by source, domain and score.

    python3 radar.py            # real run, needs SERPER_API_KEY
    python3 radar.py --demo     # sample data, no network, no key

Output sits beside the research hub (docs/index.html) and links back to it.
"""

import argparse
import datetime
import html
import json
import os
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.join(HERE, "docs")
SEEN = os.path.join(HERE, "seen.json")

# ---------------------------------------------------------------- watchlist
# LinkedIn accounts that post opportunity round-ups. Add the account NAME as it
# appears on LinkedIn - the slug is not needed, because we search by name.
WATCHLIST = [
    "Scholarships Corner",
    "Fellowship Guide",
    "Glorno Scholarships",
]

def watch_queries():
    out = []
    for name in WATCHLIST:
        out.append('site:linkedin.com/posts "%s" internship fellowship 2027' % name)
        out.append('"%s" scholarship fellowship internship application 2027' % name)
    return out


# ---------------------------------------------------------------- queries
QUERIES = [
    # aerodynamics, CFD, fluids
    'site:linkedin.com/posts internship aerodynamics 2027',
    'site:linkedin.com/posts "CFD intern" 2027',
    'CFD research internship 2027 undergraduate apply',
    'turbulence OR "moving mesh" internship 2027 research',
    # design, modelling, CAD
    'site:linkedin.com/posts internship "CAD" design 2027',
    'site:linkedin.com/posts "design engineer" intern 2027',
    'product design internship 2027 apply students mechanical',
    # automation, controls, robotics
    'site:linkedin.com/posts internship automation robotics 2027',
    'control systems internship 2027 students apply',
    'mechatronics internship 2027 apply',
    # UAV and drones
    'site:linkedin.com/posts internship UAV drone 2027',
    'UAV design internship 2027 apply',
    # space and aerospace
    'site:linkedin.com/posts internship "space" propulsion 2027',
    'space systems internship 2027 apply students',
    'aerospace internship summer 2027 apply',
    # astronomy and planetary
    'site:linkedin.com/posts astronomy research internship 2027',
    'astrophysics summer research programme 2027 undergraduate',
    'planetary science internship 2027 apply',
    # manufacturing
    'site:linkedin.com/posts "additive manufacturing" internship 2027',
    'manufacturing engineering internship 2027 apply',
] + watch_queries()

# ---------------------------------------------------------------- domains
# tag -> words that earn the tag. First match wins for the primary domain,
# but every matching tag is shown on the card.
DOMAINS = {
    'CFD & fluids':     ['cfd', 'computational fluid', 'aerodynamic', 'turbulence',
                         'fluid', 'meshing', 'openfoam', 'ansys', 'les ', 'aeroacoustic'],
    'Design & CAD':     ['design engineer', 'cad', 'catia', 'solidworks', 'nx ',
                         'product design', 'gd&t', 'modelling', 'modeling'],
    'Simulation':       ['simulation', 'fea', 'fem', 'finite element', 'multiphysics'],
    'Automation':       ['automation', 'robotic', 'mechatronic', 'plc', 'control system',
                         'autonomous', 'embedded'],
    'UAV & drones':     ['uav', 'drone', 'uas', 'unmanned', 'evtol', 'air mobility'],
    'Space & aerospace':['space', 'spacecraft', 'satellite', 'rocket', 'propulsion',
                         'launch vehicle', 'gnc', 'avionics', 'aerospace', 'orbital'],
    'Astronomy':        ['astronomy', 'astrophysic', 'planetary', 'observatory',
                         'telescope', 'cosmology', 'exoplanet', 'heliophysic'],
    'Manufacturing':    ['additive manufacturing', '3d print', 'manufacturing',
                         'machining', 'fabrication', 'composites'],
    'Structures':       ['structure', 'aeroelastic', 'stress', 'vibration', 'fatigue'],
}

# words that score, independent of domain
TOPIC_WORDS = {
    'aerodynamic': 10, 'cfd': 10, 'computational fluid': 10, 'aeroelastic': 8,
    'uav': 8, 'drone': 8, 'spacecraft': 8, 'satellite': 7, 'rocket': 7,
    'propulsion': 7, 'launch vehicle': 7, 'additive manufacturing': 7,
    '3d print': 6, 'morphing': 6, 'flight dynamics': 6, 'gnc': 6,
    'turbulence': 6, 'meshing': 5, 'ansys': 5, 'openfoam': 6, 'structures': 5,
    'design engineer': 5, 'cad': 5, 'simulation': 4, 'automation': 5,
    'robotics': 5, 'astronomy': 5, 'astrophysic': 5, 'planetary': 5,
    'manufacturing': 4, 'fea': 5, 'fem': 5, 'mechatronics': 5,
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

# ---------------------------------------------------------------- source typing
AGGREGATORS = ['unstop', 'internshala', 'naukri', 'myinternships', 'indeed',
               'linkedin.com/jobs', 'glassdoor', 'foundit', 'shine.com']
INSTITUTES = ['.edu', '.ac.', 'university', 'institute', 'iit', 'nit', 'mit.edu',
              'ethz', 'tum.de', 'kth.se', 'tudelft', 'aalto', 'imperial.ac.uk',
              'ox.ac.uk', 'cam.ac.uk', 'kaust', 'ntu.edu', 'nus.edu', 'kyoto-u',
              'tohoku', 'jaxa', 'isro', 'nasa.gov', 'esa.int', 'dlr.de', 'onera',
              'cern', 'csir', 'nal.res.in', 'iisc']
CLUBS = ['club', 'society', 'aiaa', 'ieee', 'asme', 'imche', 'racs', 'spacegeneration',
         'euroavia', 'aess', 'student chapter', 'astronomical society']


def source_of(link, title):
    hay = (link + ' ' + title).lower()
    if any(w.lower() in hay for w in WATCHLIST):
        return 'Watchlist'
    if any(k in hay for k in CLUBS):
        return 'Club / society'
    if any(k in hay for k in INSTITUTES):
        return 'Institute / lab'
    if any(k in hay for k in AGGREGATORS):
        return 'Aggregator'
    if 'linkedin.com' in hay:
        return 'LinkedIn post'
    return 'Company'


def domains_of(text):
    t = text.lower()
    return [tag for tag, words in DOMAINS.items() if any(w in t for w in words)]


def score(item):
    text = (item.get('title', '') + ' ' + item.get('snippet', '')).lower()
    s, reasons = 0, []

    topic = min(40, sum(w for k, w in TOPIC_WORDS.items() if k in text))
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
        s += 14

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
            age = (datetime.date.today() - datetime.date.fromisoformat(d[:10])).days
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


def _call(body, key):
    req = urllib.request.Request(
        'https://google.serper.dev/search',
        data=json.dumps(body).encode(),
        headers={'X-API-KEY': key, 'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode()).get('organic', [])


def fetch(query, key):
    """Serper rejects some advanced queries when a date filter is attached.
    Try with the filter, then once without it, before giving up."""
    try:
        return _call({'q': query, 'num': 10, 'tbs': 'qdr:m'}, key)
    except Exception:
        return _call({'q': query, 'num': 10}, key)


def demo_items():
    today = datetime.date.today().isoformat()
    old = (datetime.date.today() - datetime.timedelta(days=3)).isoformat()
    return [
        {'title': "We're hiring: CFD and Aerodynamics Intern, Summer 2027",
         'link': 'https://www.linkedin.com/posts/example-cfd',
         'snippet': 'Motorsport and automotive programmes. Year-long placement, interviews by '
                    'January. Stipend provided. Open to undergraduate students of all years.',
         'date': today},
        {'title': 'Summer research programme 2027 — turbulence and moving boundaries',
         'link': 'https://www.aalto.fi/en/summer-research',
         'snippet': 'Paid 12-week assistantship in a university research group. Salary EUR 2000 '
                    'per month, travel bonus. Bachelor students from second year onwards eligible.',
         'date': old},
        {'title': 'Design engineer intern — UAV airframes',
         'link': 'https://careers.example-drone.com/design-intern',
         'snippet': 'CAD, 3D printing and airframe structures for unmanned systems. '
                    'Final-year students preferred.',
         'date': old},
        {'title': 'Astronomy research internship — observatory data pipelines',
         'link': 'https://www.example-observatory.org/internships',
         'snippet': 'Undergraduate summer project in astrophysics, planetary science and '
                    'time-domain astronomy. Stipend and accommodation covered.',
         'date': today},
        {'title': 'Automation and controls internship — robotics lab',
         'link': 'https://www.iit-example.ac.in/robotics/intern',
         'snippet': 'Mechatronics, embedded control and autonomous systems. Open to all years.',
         'date': old},
        {'title': 'Aerospace internship programme — 30-day certificate',
         'link': 'https://www.linkedin.com/posts/example-mill',
         'snippet': 'Registration fee applies. WhatsApp for details. Limited seats.',
         'date': today},
    ]


def render(items, generated):
    cards = []
    for it in items:
        cls = '' if it['score'] >= 80 else ('mid' if it['score'] >= 60 else 'low')
        tags = ''.join('<span class="tag">%s</span>' % html.escape(d) for d in it['domains'])
        cards.append(f'''
      <article class="it" data-score="{it['score']}"
               data-src="{html.escape(it['source'])}"
               data-dom="{html.escape('|'.join(it['domains']))}"
               data-text="{html.escape((it['title']+' '+it['snippet']).lower())}">
        <div class="sc {cls}">{it['score']}</div>
        <div class="body">
          <div class="row"><span class="src">{html.escape(it['source'])}</span>{tags}</div>
          <a class="t" href="{html.escape(it['link'])}" target="_blank" rel="noopener">{html.escape(it['title'][:150])}</a>
          <p class="sn">{html.escape(it['snippet'][:250])}</p>
          <p class="rs">{html.escape(' · '.join(it['reasons']) or 'no strong signal')}</p>
        </div>
      </article>''')

    doms = sorted(DOMAINS)
    dom_btns = ''.join('<button data-dom="%s">%s</button>' % (html.escape(d), html.escape(d)) for d in doms)
    srcs = ['Watchlist', 'Company', 'Institute / lab', 'Club / society', 'LinkedIn post', 'Aggregator']
    src_btns = ''.join('<button data-src="%s">%s</button>' % (html.escape(s), html.escape(s)) for s in srcs)

    return f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="theme-color" content="#0b0f14">
<title>Opportunity radar — {generated}</title>
<style>
:root{{--bg:#0b0f14;--s:#111821;--line:#1e2a36;--ink:#e8eef5;--dim:#8fa3b8;
--amber:#e0a33e;--sage:#4fb286;--rust:#d1683f}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);
font:15px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif}}
.top{{position:sticky;top:0;z-index:5;background:rgba(11,15,20,.94);
border-bottom:1px solid var(--line);padding:10px 16px;display:flex;gap:14px;align-items:center;
backdrop-filter:blur(8px);overflow-x:auto}}
.top a{{color:var(--dim);text-decoration:none;font-size:12.5px;white-space:nowrap}}
.top a.on{{color:var(--amber)}}
.wrap{{max-width:860px;margin:0 auto;padding:22px 16px 70px}}
h1{{font-size:24px;margin:0 0 3px}}.sub{{color:var(--dim);font-size:12.5px;margin-bottom:16px}}
.grp{{margin-bottom:10px}}
.grp h2{{font-size:10px;letter-spacing:.1em;text-transform:uppercase;color:var(--dim);
margin:0 0 6px;font-weight:600}}
.bar{{display:flex;gap:6px;flex-wrap:wrap}}
input{{flex:1;min-width:170px;background:var(--s);border:1px solid var(--line);
color:var(--ink);border-radius:7px;padding:10px 12px;font-size:14px}}
button{{background:var(--s);border:1px solid var(--line);color:var(--dim);border-radius:7px;
padding:8px 11px;font-size:12px;cursor:pointer;min-height:38px}}
button.on{{color:var(--amber);border-color:var(--amber)}}
.it{{display:flex;gap:13px;background:var(--s);border:1px solid var(--line);
border-radius:9px;padding:13px 15px;margin-bottom:10px}}
.sc{{font-family:ui-monospace,monospace;font-size:18px;min-width:40px;text-align:right;
color:var(--sage);flex:none}}.sc.mid{{color:var(--amber)}}.sc.low{{color:var(--rust)}}
.body{{flex:1;min-width:0}}
.row{{display:flex;gap:6px;flex-wrap:wrap;margin-bottom:5px}}
.src{{font-family:ui-monospace,monospace;font-size:9.5px;letter-spacing:.06em;
text-transform:uppercase;color:var(--dim);border:1px solid var(--line);
padding:2px 6px;border-radius:3px}}
.tag{{font-size:10px;color:var(--sage);border:1px solid rgba(79,178,134,.4);
padding:2px 6px;border-radius:3px}}
.t{{color:#7fb2e5;text-decoration:none;font-weight:600;font-size:14.5px;display:block}}
.t:hover{{text-decoration:underline}}
.sn{{font-size:12.8px;color:#c3cedb;margin:5px 0 0}}
.rs{{font-size:11.5px;color:var(--dim);margin:6px 0 0;font-family:ui-monospace,monospace}}
footer{{margin-top:24px;font-size:11.5px;color:var(--dim);border-top:1px solid var(--line);
padding-top:12px}}
</style></head><body>

<nav class="top">
  <a href="index.html">Research hub</a>
  <a href="radar.html" class="on">Radar</a>
</nav>

<div class="wrap">
<h1>Opportunity radar</h1>
<div class="sub">{generated} · {len(items)} scored, best first · rebuilt automatically each morning</div>

<div class="grp"><h2>Search</h2>
  <div class="bar"><input id="q" type="search" placeholder="Filter by word — CFD, UAV, astronomy, CAD…"></div>
</div>

<div class="grp"><h2>Score</h2>
  <div class="bar" id="bs">
    <button data-min="0" class="on">All</button><button data-min="60">60+</button>
    <button data-min="70">70+</button><button data-min="80">80+</button>
  </div>
</div>

<div class="grp"><h2>Source</h2>
  <div class="bar" id="bsrc">
    <button data-src="" class="on">All sources</button>{src_btns}
  </div>
</div>

<div class="grp"><h2>Domain</h2>
  <div class="bar" id="bdom">
    <button data-dom="" class="on">All domains</button>{dom_btns}
  </div>
</div>

<div id="list">{''.join(cards)}</div>

<footer>Scored on topic fit 40 · open to early-year students 25 · paid or funded 15 ·
recency 10 · source legitimacy 10. This page ranks leads, not verified vacancies —
open the original posting before applying, and never pay a fee to start an internship.</footer>
</div>

<script>
var q=document.getElementById('q'), items=[].slice.call(document.querySelectorAll('.it')),
    min=0, src='', dom='';
function pick(group, key, value){{
  [].slice.call(document.querySelectorAll(group+' button')).forEach(function(b){{
    b.classList.toggle('on', b.dataset[key] === value);
  }});
}}
function apply(){{
  var t=(q.value||'').toLowerCase();
  items.forEach(function(el){{
    var ok = Number(el.dataset.score) >= min
          && (!src || el.dataset.src === src)
          && (!dom || el.dataset.dom.split('|').indexOf(dom) > -1)
          && (!t || el.dataset.text.indexOf(t) > -1);
    el.style.display = ok ? '' : 'none';
  }});
}}
q.addEventListener('input', apply);
[].slice.call(document.querySelectorAll('#bs button')).forEach(function(b){{
  b.addEventListener('click', function(){{ min=Number(b.dataset.min); pick('#bs','min',b.dataset.min); apply(); }});
}});
[].slice.call(document.querySelectorAll('#bsrc button')).forEach(function(b){{
  b.addEventListener('click', function(){{ src=b.dataset.src; pick('#bsrc','src',src); apply(); }});
}});
[].slice.call(document.querySelectorAll('#bdom button')).forEach(function(b){{
  b.addEventListener('click', function(){{ dom=b.dataset.dom; pick('#bdom','dom',dom); apply(); }});
}});
</script></body></html>'''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--demo', action='store_true')
    args = ap.parse_args()

    generated = datetime.date.today().strftime('%d %B %Y')
    if args.demo:
        raw = demo_items()
    else:
        key = os.environ.get('SERPER_API_KEY')
        if not key:
            sys.exit('SERPER_API_KEY is not set. Use --demo to test the renderer.')
        raw, last_error, failed = [], None, 0
        for q in QUERIES:
            try:
                raw += fetch(q, key)
            except Exception as exc:
                failed += 1
                last_error = exc
                print('query failed:', q, exc, file=sys.stderr)
        if not raw:
            sys.exit(
                'All %d queries failed. The search API rejected every request.\n'
                'Last error: %s\n\n'
                'Most likely the SERPER_API_KEY secret is wrong, expired, or out of credits.\n'
                'Check it at serper.dev, then update Settings > Secrets and variables > Actions.'
                % (failed, last_error))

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
        by_link[link] = True
        s, reasons = score(it)
        text = it.get('title', '') + ' ' + it.get('snippet', '')
        scored.append({'title': it.get('title', ''), 'link': link,
                       'snippet': it.get('snippet', ''), 'date': it.get('date', ''),
                       'score': s, 'reasons': reasons,
                       'source': source_of(link, it.get('title', '')),
                       'domains': domains_of(text) or ['Other'],
                       'new': link not in seen})

    scored.sort(key=lambda x: -x['score'])
    top = scored[:40]

    os.makedirs(DOCS, exist_ok=True)
    open(os.path.join(DOCS, 'radar.html'), 'w', encoding='utf-8').write(render(top, generated))
    json.dump(top, open(os.path.join(DOCS, 'data.json'), 'w'), indent=1)

    today = datetime.date.today().isoformat()
    for it in scored:
        seen[it['link']] = today
    cutoff = (datetime.date.today() - datetime.timedelta(days=120)).isoformat()
    json.dump({k: v for k, v in seen.items() if v >= cutoff}, open(SEEN, 'w'), indent=1)

    print('scored %d unique, kept %d, %d new' % (len(scored), len(top),
          sum(1 for i in top if i['new'])))


if __name__ == '__main__':
    main()
