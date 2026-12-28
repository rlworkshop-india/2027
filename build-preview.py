"""Render simple, immediately deployable static pages from the Quarto sources.
Requires Pandoc; Quarto remains the normal editing/rendering workflow.
"""
from pathlib import Path
import re, subprocess
from html.parser import HTMLParser

base = Path(__file__).resolve().parent
css = (base/'styles.css').read_text()
extra = """
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{background:#fff;margin:0}
.site-header{border-bottom:1px solid var(--rl-line);background:#fff}
.site-nav{max-width:1250px;margin:auto;display:flex;align-items:center;justify-content:space-between;gap:24px;padding:17px 28px;flex-wrap:wrap}
.site-brand{font-weight:750;color:var(--rl-ink);font-size:1.1rem;text-decoration:none}
.site-links{display:flex;align-items:center;gap:20px;flex-wrap:wrap}
.site-links a{color:#375267;text-decoration:none;font-size:.94rem;font-weight:550}
.site-links a:hover,.site-links a:focus{color:#237a79;text-decoration:underline}
main{max-width:1250px;margin:auto;padding:12px 28px 45px}
main a{color:#176969;text-decoration:underline;text-underline-offset:3px}
.rl-content h2:first-child{margin-top:0}
.site-footer{padding:20px 28px;border-top:1px solid var(--rl-line);color:var(--rl-muted);font-size:.92rem;text-align:center}
.page-title{font-size:clamp(1.8rem,4vw,3rem);line-height:1.15;margin:1.6rem 0}
.speakers-link{display:inline-block;background:#173e56;color:#fff!important;font-weight:650;padding:.65rem 1.05rem;border-radius:6px;text-decoration:none!important}
@media(max-width:700px){main{padding:2px 16px 28px}.site-nav{padding:14px 16px;gap:8px}.site-links{gap:12px}.site-links a{font-size:.86rem}}
"""
def md(file):
    raw = (base/file).read_text()
    body = raw.split('---',2)[2].strip()
    return subprocess.check_output(['pandoc','-f','markdown+fenced_divs+raw_html+raw_attribute','-t','html'],input=body,text=True)

home = md('index.qmd')
# Use the same navigation as the Quarto site. Include a separate speakers page.
nav = '<header class="site-header"><nav class="site-nav" aria-label="Main navigation"><a class="site-brand" href="index.html">RL Workshop 2027</a><div class="site-links"><a href="index.html">Home</a><a href="speakers.html">Speakers</a><a href="index.html#programme">Programme</a><a href="index.html#registration">Registration</a><a href="index.html#venue">Venue</a><a href="index.html#organizers">Organizers</a><a href="https://events.csa.iisc.ac.in/rlworkshop2026/">Past edition</a></div></nav></header>'
def document(title, body, nav_html=nav):
    return f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{title}</title><style>{css}{extra}</style></head><body>{nav_html}<main>{body}</main><footer class="site-footer">Reinforcement Learning Workshop 2027 · Hosted by CSA, IISc, Bengaluru</footer></body></html>'

speakers = md('speakers.qmd')
# Student instructions remain in source rather than the published HTML.
speakers = re.sub(r'<!--.*?-->', '', speakers, flags=re.S)
speakers = speakers.replace('<h1 id="speakers">','<h1 id="speakers" class="page-title">')
out = base/'docs'
out.mkdir(exist_ok=True)
(out/'index.html').write_text(document('Reinforcement Learning Workshop 2027 (Fourth Edition)',home))
(out/'speakers.html').write_text(document('Speakers – Reinforcement Learning Workshop 2027',speakers))
(out/'.nojekyll').touch()

# Self-contained single file for immediate GitHub Pages publication from main/root.
# The full Quarto package is preferred for ongoing maintenance.
single_nav = nav.replace('href="index.html"', 'href="#workshop-title"').replace('href="speakers.html"','href="#speakers"').replace('href="index.html#','href="#')
speaker_content = speakers.replace('<h1 id="speakers" class="page-title">Speakers</h1>','<h2 id="speakers">Speakers</h2>').replace('<h2 id="tutorial-speakers">','<h3 id="tutorial-speakers">').replace('Tutorial speakers</h2>','Tutorial speakers</h3>').replace('<h2 id="invited-research-speakers">','<h3 id="invited-research-speakers">').replace('Invited research speakers</h2>','Invited research speakers</h3>')
single_body=home.replace('<h2 id="registration">',speaker_content+'<h2 id="registration">')
single= document('Reinforcement Learning Workshop 2027 (Fourth Edition)',single_body,single_nav)
class PageCheck(HTMLParser):
    def __init__(self):
        super().__init__(); self.ids=set(); self.href=[]; self.h1=0; self.pre=0
    def handle_starttag(self, tag, attrs):
        a=dict(attrs)
        if 'id' in a: self.ids.add(a['id'])
        if tag=='h1': self.h1+=1
        if tag=='pre': self.pre+=1
        if tag=='a': self.href.append(a.get('href',''))
for name,data in [('docs/index.html',(out/'index.html').read_text()),('docs/speakers.html',(out/'speakers.html').read_text()),('single index.html',single)]:
    test=PageCheck(); test.feed(data); assert test.h1==1 and test.pre==0,(name,test.h1,test.pre)
    assert all(h[1:] in test.ids for h in test.href if h.startswith('#')),(name,test.ids)
    print(name, 'verified:', len(test.ids),'section IDs;',len(test.href),'links')
(base/'standalone').mkdir(exist_ok=True)
(base/'standalone'/'index.html').write_text(single)
