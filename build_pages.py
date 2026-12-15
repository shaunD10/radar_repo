# -*- coding: utf-8 -*-
"""Builds docs/programmes.html, resets docs/radar.html to a clean pending state,
and patches docs/index.html (nav labels + link to the new page)."""

import html
import json
import os

DOCS = "/scratch/work/site2/docs"

# ---------------------------------------------------------------- programmes
# [name, host, country, region, length, funding, eligibility, window,
#  deadline (ISO or ""), link, cost: funded|fee|dead]
PROG = [
 ("UTRIP — University of Tokyo Research Internship", "University of Tokyo, School of Science", "Japan", "Asia",
  "6 consecutive weeks, summer", "No fees. Free accommodation plus a one-time JPY 140,000 allowance for students from Asian countries.",
  "Completed at least one full year of a bachelor's. Second-year students in four-year degrees are explicitly encouraged.",
  "Applications 12 Nov – 25 Dec 2026", "2026-12-25",
  "https://www.s.u-tokyo.ac.jp/en/utrip/", "funded", "yes"),

 ("AScI International Summer Research Programme", "Aalto University", "Finland", "Europe",
  "12 weeks, June–August", "EUR 2,000+ per month, plus EUR 800 travel bonus from outside Europe, housing help.",
  "Second year or above, worldwide. India is the largest source country.",
  "Applications 7–31 January 2027", "2027-01-31",
  "https://www.aalto.fi/en/aalto-university-science-institute-asci/aalto-university-science-institute-international-summer-research-programme", "funded", "yes"),

 ("Visiting Student Research Program (VSRP)", "KAUST", "Saudi Arabia", "Middle East",
  "2–6 months, rolling", "USD 1,000 per month, private room and bathroom, return airfare, no application fee.",
  "Third year or above. GPA 3.5/4.0 or equivalent — 8.67/10 is borderline.",
  "Rolling all year; apply 6+ weeks before you want to start", "",
  "https://admissions.kaust.edu.sa/study/internships", "funded", "no"),

 ("SIPGA — Singapore International Pre-Graduate Award", "A*STAR", "Singapore", "Asia",
  "2–6 months", "SGD 2,000 per month. Flights not covered.",
  "Third or fourth year bachelor's, or master's, in STEM.",
  "15 February 2027 for attachments from July", "2027-02-15",
  "https://www.a-star.edu.sg/sipga", "funded", "no"),

 ("Research Exchange Programme (REP)", "Shibaura Institute of Technology", "Japan", "Asia",
  "3 months and up", "Tuition and admission waived. You pay a JPY 30,000 application fee and must prove JPY 130,000/month.",
  "Third year at the start of the programme; nomination by your own university required.",
  "Apply 1–28 February 2027 for a July/August start", "2027-02-28",
  "https://www.shibaura-it.ac.jp/en/study/exchange_programs/research.html", "fee", "no"),

 ("CERN Summer Student Programme", "CERN", "Switzerland", "Europe",
  "2 months, June–August", "Around CHF 94 per day plus a travel allowance.",
  "Six completed semesters at the start — you qualify for summer 2028, not 2027.",
  "Applications roughly November–January for the following summer", "",
  "https://careers.cern/summer", "funded", "no"),

 ("E3 — Excellence in Engineering Summer Internship", "EPFL", "Switzerland", "Europe",
  "Summer, 8–10 weeks", "Stipend and accommodation support.",
  "Second year and above, engineering.",
  "Closed 1 November 2026; next call autumn 2027", "2026-11-01",
  "https://www.epfl.ch/education/studies/en/student-exchanges/summer-programs/", "funded", "check"),

 ("Globalink Research Internship", "Mitacs", "Canada", "North America",
  "12 weeks, summer", "Fully funded: stipend, flights, housing.",
  "Second or third year. Your institute must be on the approved list — verify NITK.",
  "Closed 16 September 2026; next call August–September 2027", "2026-09-16",
  "https://www.mitacs.ca/our-programs/globalink-research-internship-students/", "funded", "yes"),

 ("Summer Research Fellowship Programme", "Indian Academy of Sciences / INSA / NASI", "India", "India",
  "2 months", "Fellowship plus travel support.",
  "Undergraduate and postgraduate students at Indian institutions.",
  "Closed 30 November 2026; results from late April 2027", "2026-11-30",
  "https://webjapps.ias.ac.in/", "funded", "check"),

 ("SURGE — Summer Undergraduate Research Grant", "IIT Kanpur", "India", "India",
  "8 weeks, May–July", "Stipend for high CPI; a programme fee applies.",
  "Third year (semesters V/VI) for students from other institutes.",
  "Expected February 2027", "2027-02-22",
  "https://surge.iitk.ac.in/", "fee", "no"),

 ("Summer Fellowship Programme (SFP)", "IIT Madras", "India", "India",
  "Around 2 months", "Stipend, details vary by department.",
  "Students from other institutes; year requirements vary by department.",
  "Expected early March 2027", "",
  "https://www.iitm.ac.in/", "funded", "check"),

 ("SURE — Summer Undergraduate Research Exposure", "IIT Hyderabad", "India", "India",
  "Around 2 months", "Stipend, details vary by department.",
  "Students from other institutes; check the year rule on the notice.",
  "Expected February–March 2027", "",
  "https://iith.ac.in/", "funded", "check"),

 ("WISE — Working Internships in Science and Engineering", "DAAD", "Germany", "Europe",
  "2–3 months", "Was around EUR 861 per month plus travel and insurance.",
  "Indian undergraduates in semester V/VI. The programme is discontinued.",
  "No longer offered", "2024-11-01",
  "https://www.daad.de/en/", "dead", "no"),
 ("Summer Internship Programme", "IIST — Indian Institute of Space Science and Technology", "India", "India",
  "1–2 months, June–July", "No fee to apply and no stipend. Hostel at subsidised rates, roughly Rs 100 admin charge.",
  "Regular UG or PG student at an Indian institution, CGPA 6.5 or above, NOC from your HoD. ISRO's own institute.",
  "Projects announced in March, internship June–July", "2027-03-31",
  "https://iist.ac.in/summer-internship", "fee", "yes"),

 ("Internship slot INT-09", "VSSC — Vikram Sarabhai Space Centre, ISRO", "India", "India",
  "21–45 days, 1 May – 31 July 2027", "No fee and no stipend. Guest house may be available on charges.",
  "BE/BTech with the 4th semester completed at the time of applying. Check whether your semester 4 ends before the window closes.",
  "Applications 15 February – 15 March 2027", "2027-03-15",
  "https://vsscinternship.vssc.gov.in/HRDD_LOGIN/", "fee", "check"),

 ("Visiting Students' Research Programme (VSRP)", "NCRA-TIFR", "India", "India",
  "May–July, about 3 months", "Stipend of about Rs 9,000 per month, hostel on campus, return train fare.",
  "Entering the FINAL year of a B.Sc., B.Tech or M.Sc. Outstanding participants can be offered a PhD scholarship. Not open to second years.",
  "Applications mid-January to mid-February", "2027-02-16",
  "https://www.ncra.tifr.res.in/students/external-students/vsrp", "funded", "no"),

 ("Vacation Students' Programme (VSP)", "IUCAA — Inter-University Centre for Astronomy and Astrophysics", "India", "India",
  "7 weeks, summer", "Rs 10,000 stipend, free campus lodging, second-class return rail fare.",
  "B.Tech or B.E. third and final year, or M.Sc. first year. Not open to second years.",
  "Applications open in March", "2027-04-06",
  "https://www.iucaa.in/en/education/summer-winter-programmes", "funded", "no"),

 ("Summer Internship Programme (SIP)", "PRL — Physical Research Laboratory, ISRO", "India", "India",
  "2 months, 11 May – 10 July", "No stipend. Hybrid mode, part offline and part online.",
  "UG or PG student at an Indian institution, 60% or CGPA 6.32. You must find a PRL supervisor and get their consent BEFORE applying.",
  "Applications roughly 13 March – 6 April", "2027-04-06",
  "https://www.prl.res.in/prl-eng/opportunities/summer_internship_program", "fee", "yes"),

 ("Internship and Project Trainee schemes", "ISRO / Department of Space, all centres", "India", "India",
  "Up to 45 days as an intern", "No stipend, no accommodation, no fee.",
  "UG, PG or PhD student, Indian citizen, 60% or CGPA 6.32. Each centre runs its own portal and its own window.",
  "Varies by centre — start with VSSC and URSC", "",
  "https://www.isro.gov.in/Internship.html", "fee", "check"),
 ("Aerospace Summer Programme (ASP)", "ISAE-SUPAERO and the ISAE Group", "France", "Europe",
  "1 June – 2 July 2027, four French cities", "EUR 6,500 for partner-university students, EUR 8,000 individual. Covers teaching, accommodation, most meals and travel between sites.",
  "Junior or senior undergraduates; the syllabus lists third year of a bachelor's as the prerequisite. 12 ECTS.",
  "Apply by 18 January 2027", "2027-01-18",
  "https://www.isae-supaero.fr/en/academics/our-semesters-short-programs/aerospace-summer-program/", "fee", "no"),

 ("T-SRIP — STEM Research Internship Programme", "Tohoku University", "Japan", "Asia",
  "6 weeks, 28 June – 6 August 2027", "JPY 647,700 total for programme and hotel. A JASSO scholarship of JPY 160,000 exists for outstanding students.",
  "Third or fourth year undergraduates — AND you must be at one of their partner universities. India is not on that list.",
  "Nominations run through partner universities in spring", "",
  "https://www.insc.tohoku.ac.jp/english/short/tsrip2025/", "fee", "no"),
]

CSS = """
:root{--bg:#0a0e13;--s:#0f151d;--s2:#131b25;--line:rgba(255,255,255,.07);
--line2:rgba(255,255,255,.13);--ink:#e9eff6;--dim:#8b9cb0;--dim2:#647585;
--amber:#dfa145;--sage:#57b98d;--rust:#cf6a44;--blue:#7fb2e5}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--ink);
font:15px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,sans-serif;
-webkit-font-smoothing:antialiased;text-rendering:optimizeLegibility}
.top{position:sticky;top:0;z-index:9;background:rgba(10,14,19,.9);backdrop-filter:blur(14px);
border-bottom:1px solid var(--line);padding:0 18px;display:flex;gap:22px;align-items:center;
height:52px;overflow-x:auto}
.top .brand{font-family:ui-monospace,SFMono-Regular,monospace;font-size:10px;letter-spacing:.16em;
text-transform:uppercase;color:var(--dim2);white-space:nowrap}
.top a{color:var(--dim);text-decoration:none;font-size:13px;white-space:nowrap;
padding:4px 0;border-bottom:1px solid transparent}
.top a:hover{color:var(--ink)}
.top a.on{color:var(--amber);border-bottom-color:var(--amber)}
.wrap{max-width:880px;margin:0 auto;padding:34px 18px 90px}
h1{font-size:clamp(26px,5vw,34px);line-height:1.15;letter-spacing:-.02em;margin:0 0 8px;font-weight:650}
.lede{color:var(--dim);font-size:14.5px;margin:0 0 26px;max-width:62ch}
.kick{font-family:ui-monospace,monospace;font-size:10px;letter-spacing:.16em;text-transform:uppercase;
color:var(--amber);margin-bottom:10px}
.grp{margin:0 0 12px}
.grp h2{font-family:ui-monospace,monospace;font-size:9.5px;letter-spacing:.14em;text-transform:uppercase;
color:var(--dim2);margin:0 0 7px;font-weight:500}
.bar{display:flex;gap:6px;flex-wrap:wrap}
input{flex:1;min-width:180px;background:var(--s);border:1px solid var(--line);color:var(--ink);
border-radius:8px;padding:11px 13px;font-size:14px;outline:none}
input:focus{border-color:var(--line2)}
button{background:var(--s);border:1px solid var(--line);color:var(--dim);border-radius:8px;
padding:8px 12px;font-size:12px;cursor:pointer;min-height:38px;transition:.15s}
button:hover{color:var(--ink);border-color:var(--line2)}
button.on{color:var(--amber);border-color:rgba(223,161,69,.55);background:rgba(223,161,69,.08)}
.card{background:var(--s);border:1px solid var(--line);border-radius:11px;padding:17px 18px;
margin-bottom:11px;transition:.18s}
.card:hover{border-color:var(--line2);background:var(--s2)}
.card h3{margin:0 0 4px;font-size:16px;font-weight:640;letter-spacing:-.01em;line-height:1.3}
.card h3 a{color:var(--ink);text-decoration:none}
.card h3 a:hover{color:var(--blue)}
.host{font-size:12.5px;color:var(--dim);margin:0 0 10px}
.row{display:flex;gap:7px;flex-wrap:wrap;margin-bottom:11px;align-items:center}
.chip{font-family:ui-monospace,monospace;font-size:9.5px;letter-spacing:.07em;text-transform:uppercase;
padding:3px 8px;border-radius:4px;border:1px solid var(--line2);color:var(--dim)}
.chip.free{color:var(--sage);border-color:rgba(87,185,141,.4);background:rgba(87,185,141,.07)}
.chip.fee{color:var(--amber);border-color:rgba(223,161,69,.4);background:rgba(223,161,69,.07)}
.chip.dead{color:var(--rust);border-color:rgba(207,106,68,.4);background:rgba(207,106,68,.07)}
.chip.open{color:var(--sage);border-color:rgba(87,185,141,.4)}
.chip.soon{color:var(--amber);border-color:rgba(223,161,69,.4)}
.chip.closed{color:var(--dim2)}
.facts{display:grid;gap:6px;font-size:13px;color:#c2ced9}
.facts div{display:flex;gap:9px}
.facts b{color:var(--dim2);font-family:ui-monospace,monospace;font-size:9.5px;letter-spacing:.09em;
text-transform:uppercase;min-width:74px;padding-top:3px;font-weight:500;flex:none}
.dl{margin-top:11px;font-family:ui-monospace,monospace;font-size:11.5px;color:var(--amber)}
.dl.over{color:var(--dim2)}
.empty{text-align:center;padding:70px 20px;color:var(--dim)}
.empty b{display:block;color:var(--ink);font-size:17px;margin-bottom:8px;font-weight:600}
footer{margin-top:36px;padding-top:16px;border-top:1px solid var(--line);font-size:11.5px;
color:var(--dim2);line-height:1.7}
@media(max-width:620px){
 .wrap{padding:24px 15px 70px}
 .card{padding:15px}
 .facts div{flex-direction:column;gap:1px}
 .facts b{min-width:0}
}
"""

NAV = """<nav class="top">
  <span class="brand">Shaunak</span>
  <a href="index.html">Research hub</a>
  <a href="radar.html">Radar</a>
  <a href="programmes.html" class="{on}">Programmes</a>
</nav>"""


def programme_cards():
    out = []
    for (name, host, country, region, length, funding, elig, window, dl, link, cost, open2) in PROG:
        cost_chip = {'funded': '<span class="chip free">Funded</span>',
                     'fee': '<span class="chip fee">You pay some</span>',
                     'dead': '<span class="chip dead">Discontinued</span>'}[cost]
        out.append(f'''
      <article class="card prog" data-region="{html.escape(region)}"
               data-cost="{cost}" data-dl="{html.escape(dl)}" data-open2="{open2}"
               data-text="{html.escape((name+' '+host+' '+country+' '+elig+' '+funding).lower())}">
        <h3><a href="{html.escape(link)}" target="_blank" rel="noopener">{html.escape(name)}</a></h3>
        <p class="host">{html.escape(host)} · {html.escape(country)}</p>
        <div class="row">{cost_chip}<span class="chip">{html.escape(region)}</span>
          <span class="chip">{html.escape(length)}</span>
          <span class="chip status"></span></div>
        <div class="facts">
          <div><b>Funding</b><span>{html.escape(funding)}</span></div>
          <div><b>Who</b><span>{html.escape(elig)}</span></div>
          <div><b>Window</b><span>{html.escape(window)}</span></div>
        </div>
        <div class="dl" data-iso="{html.escape(dl)}"></div>
      </article>''')
    return "".join(out)


def build_programmes():
    body = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="theme-color" content="#0a0e13">
<title>Programme tracker</title><style>{CSS}</style></head><body>
{NAV.format(on="on")}
<div class="wrap">
  <div class="kick">Institute programmes</div>
  <h1>Programme tracker</h1>
  <p class="lede">University-run summer research programmes, with the money and the eligibility stated plainly.
  Deadlines count down live. Verify every one on the host's page before you spend an evening on the form.</p>

  <div class="grp"><h2>Search</h2>
    <div class="bar"><input id="q" type="search" placeholder="Filter — Japan, funded, second year…"></div></div>

  <div class="grp"><h2>Money</h2>
    <div class="bar" id="bcost">
      <button data-cost="" class="on">All</button>
      <button data-cost="funded">Fully funded</button>
      <button data-cost="fee">Some cost to me</button>
    </div></div>

  <div class="grp"><h2>Eligibility</h2>
    <div class="bar" id="bopen">
      <button data-open2="" class="on">All</button>
      <button data-open2="yes">Open to second year</button>
      <button data-open2="check">Check the year rule</button>
    </div></div>

  <div class="grp"><h2>Region</h2>
    <div class="bar" id="breg">
      <button data-region="" class="on">All</button>
      <button data-region="Asia">Asia</button>
      <button data-region="Europe">Europe</button>
      <button data-region="India">India</button>
      <button data-region="North America">North America</button>
      <button data-region="Middle East">Middle East</button>
    </div></div>

  <div id="list">{programme_cards()}</div>

  <footer>Dates are from the host's own pages, read in December 2026. A blank deadline means rolling or
  not yet announced — check the link. "Funded" means the programme pays you; "some cost to me" means a fee,
  flights or living costs fall on you.</footer>
</div>
<script>
var q=document.getElementById('q'), cards=[].slice.call(document.querySelectorAll('.prog')),
    cost='', reg='', op='';
var today=new Date(); today.setHours(0,0,0,0);
cards.forEach(function(c){{
  var iso=c.querySelector('.dl').dataset.iso, el=c.querySelector('.dl'),
      st=c.querySelector('.chip.status');
  if(!iso){{ st.textContent='rolling'; st.className='chip status'; el.textContent='No fixed deadline — check the host page'; el.classList.add('over'); return; }}
  var d=new Date(iso+'T23:59:59'), days=Math.round((d-today)/86400000);
  if(days < 0){{ st.textContent='closed'; st.className='chip status closed';
     el.textContent='Closed '+Math.abs(days)+' days ago'; el.classList.add('over'); }}
  else if(days === 0){{ st.textContent='last day'; st.className='chip status open';
     el.textContent='Closes today'; }}
  else {{ st.textContent=days+' days left'; st.className='chip status '+(days<=21?'open':'soon');
     el.textContent=days+' days left · '+d.toLocaleDateString('en-GB',{{day:'numeric',month:'short',year:'numeric'}}); }}
}});
function pick(g,k,v){{[].slice.call(document.querySelectorAll(g+' button')).forEach(function(b){{
  b.classList.toggle('on', b.dataset[k]===v);}});}}
function apply(){{
  var t=(q.value||'').toLowerCase();
  cards.forEach(function(c){{
    var ok=(!cost||c.dataset.cost===cost)&&(!reg||c.dataset.region===reg)&&(!op||c.dataset.open2===op)
          &&(!t||c.dataset.text.indexOf(t)>-1);
    c.style.display=ok?'':'none';
  }});
}}
q.addEventListener('input',apply);
[].slice.call(document.querySelectorAll('#bcost button')).forEach(function(b){{
  b.addEventListener('click',function(){{cost=b.dataset.cost;pick('#bcost','cost',cost);apply();}});}});
[].slice.call(document.querySelectorAll('#breg button')).forEach(function(b){{
  b.addEventListener('click',function(){{reg=b.dataset.region;pick('#breg','region',reg);apply();}});}});
[].slice.call(document.querySelectorAll('#bopen button')).forEach(function(b){{
  b.addEventListener('click',function(){{op=b.dataset.open2;pick('#bopen','open2',op);apply();}});}});
</script></body></html>'''
    open(os.path.join(DOCS, "programmes.html"), "w", encoding="utf-8").write(body)
    print("programmes.html", len(body), "bytes,", len(PROG), "entries")


def build_pending_radar():
    body = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="theme-color" content="#0a0e13">
<title>Opportunity radar</title><style>{CSS}</style></head><body>
{NAV.format(on="")}
<div class="wrap">
  <div class="kick">Live feed</div>
  <h1>Opportunity radar</h1>
  <p class="lede">Scored against your profile every morning at 07:00 IST. Filterable by source, domain and score.</p>
  <div class="empty">
    <b>No results yet</b>
    This page is filled by the scheduled job. Open the <b>Actions</b> tab in the repository,
    run <i>Daily opportunity radar</i>, and refresh. Until that job succeeds, nothing here is real —
    which is why no placeholder listings are shown.
  </div>
  <footer>Scored on topic fit 40 · open to early-year students 25 · paid or funded 15 · recency 10 ·
  source legitimacy 10. Ranks leads, not verified vacancies.</footer>
</div></body></html>'''
    open(os.path.join(DOCS, "radar.html"), "w", encoding="utf-8").write(body)
    print("radar.html reset to pending state")


def patch_hub():
    p = os.path.join(DOCS, "index.html")
    s = open(p, encoding="utf-8").read()
    old = ("drs:'DRS project',roadmap:'Roadmap',fellowships:'Fellowships',beyond:'Beyond academia',mail:'Cold mail',\n"
           "      resources:'Resources',log:'Log'})[id];")
    new = ("drs:'DRS project',roadmap:'Roadmap',fellowships:'Fellowships',funded:'Funded routes',"
           "artemis:'Artemis track',beyond:'Beyond academia',openings:'Live openings',mail:'Cold mail',\n"
           "      resources:'Resources',log:'Log'})[id] || id;")
    if old in s:
        s = s.replace(old, new)
        print("nav labels fixed")
    else:
        print("WARNING: label map pattern not found")

    if 'href="programmes.html"' not in s:
        s = s.replace('<a class="rlink" href="radar.html"><span class="n">&#8594;</span>Opportunity radar</a>',
                      '<a class="rlink" href="radar.html"><span class="n">&#8594;</span>Opportunity radar</a>\n'
                      '  <a class="rlink" href="programmes.html"><span class="n">&#8594;</span>Programme tracker</a>')
        print("programme link added")
    open(p, "w", encoding="utf-8").write(s)


if __name__ == "__main__":
    build_programmes()
    build_pending_radar()
    patch_hub()
