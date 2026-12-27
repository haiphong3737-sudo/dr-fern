import re, markdown, shutil, os, html, json
from urllib.parse import quote_plus
SRC='/home/claude/drfern/book.md'
TAG='drfernsite-20'
OUT='/home/claude/site/docs'
shutil.rmtree(OUT,ignore_errors=True); os.makedirs(OUT)
txt=open(SRC).read()
def amz(q): return f'https://www.amazon.com/s?k={quote_plus(q)}&tag={TAG}'
BOOK=f'https://www.amazon.com/dp/B0HV56FLNJ?tag={TAG}'  # Kindle edition (colour photos); paperback ASIN B0HW2VWSB1
TOOLS={
 'meter':('Soil moisture meter','soil moisture meter for houseplants','A probe that reads moisture deeper in the pot than your finger can reach. Handy for big pots and for plants you tend to overwater. Treat the reading as a second opinion, not the boss.'),
 'pots':('Pots with drainage holes','plastic plant pots with drainage holes','The single cheapest fix for soggy roots. Pick a size only 1–2 inches wider than the root ball.'),
 'terra':('Terracotta pots','terracotta pots with drainage hole','Unglazed clay breathes and dries faster than plastic, a good match for snake plants, succulents and anyone who loves the watering can.'),
 'mix':('Indoor potting mix','indoor potting mix for houseplants','Fresh, peat- or coir-based indoor mix. Never use garden soil indoors; it packs down and stays wet.'),
 'cactus':('Cactus & succulent mix','cactus and succulent potting mix','A grittier, faster-draining mix for snake plants, jade and other plants that hate wet feet.'),
 'perlite':('Perlite','perlite for potting mix','Mix a handful into regular potting soil to add air pockets and speed up drainage.'),
 'light':('LED grow light','LED grow light for indoor plants','A simple clip-on or bar LED light rescues pale, stretched plants in dark rooms and winter. Full-spectrum white light is easiest to live with.'),
 'snips':('Pruning snips','pruning snips for houseplants','Small, sharp snips make clean cuts that heal fast. Wipe the blades with rubbing alcohol between plants.'),
 'lens':('Magnifying glass / hand lens','10x hand lens magnifier','Spider mites, young scale and thrips are tiny. A 10x lens turns guessing into seeing.'),
 'yellowcards':('Yellow sticky cards','yellow sticky traps for fungus gnats','Cheap early-warning system. Stick one at soil level to count fungus gnats and catch adults.'),
 'bluecards':('Blue sticky cards','blue sticky traps for thrips','Thrips are drawn to blue. Use them to check whether thrips are present and how many.'),
 'swabs':('Cotton swabs','cotton swabs','For dabbing mealybugs and scale with rubbing alcohol, one bug at a time. Test on one leaf first.'),
 'sprayer':('Fine-mist spray bottle','fine mist spray bottle for plants','For rinsing leaves and spraying soapy-water treatments evenly on the undersides of leaves.'),
 'hygro':('Thermometer–hygrometer','indoor thermometer hygrometer','Shows room temperature and humidity at a glance. Useful near windows, heaters and holiday plants.'),
 'curtain':('Sheer curtain','sheer curtains','Softens harsh afternoon sun in a south or west window so leaves do not scorch.'),
 'can':('Long-spout watering can','indoor watering can long spout','A narrow spout lets you water the soil, not the leaves or the crown, and stop before the saucer floods.'),
}
CASE_TOOLS={1:['meter','pots'],2:['can','hygro'],3:['light'],4:['snips','sprayer'],5:['curtain'],6:['mix','terra'],7:['mix','perlite'],8:['pots','mix'],9:['snips','can'],10:['yellowcards','meter'],11:['swabs','lens'],12:['lens','sprayer'],13:['swabs','lens'],14:['bluecards','lens'],15:['hygro'],16:['hygro','light'],17:['light','meter'],18:['meter','light'],19:['cactus','terra'],20:['pots','meter']}
cases=re.split(r'\n(?=# Case \d+)',txt)
endmark=re.compile(r'\n# (Part \d|Symptom Finder)')
pages=[]
for c in cases[1:]:
    c=endmark.split(c)[0]
    m=re.match(r'# Case (\d+) — (.+)',c); n=int(m.group(1)); title=m.group(2).strip()
    secs=dict()
    for s in re.split(r'\n(?=## )',c)[1:]:
        h=s.split('\n',1)[0][3:].strip(); body=s.split('\n',1)[1] if '\n' in s else ''
        secs[h]=body.strip()
    def get(prefix):
        for k,v in secs.items():
            if k.startswith(prefix): return v
        return ''
    slug=f"case-{n:02d}-"+re.sub(r'[^a-z0-9]+','-',title.lower()).strip('-')[:50]
    pages.append(dict(n=n,title=title,slug=slug,glance=get('At a Glance'),exam=get("Dr. Fern's Exam"),exam_h=[k for k in secs if k.startswith("Dr. Fern's Exam")][0] if any(k.startswith("Dr. Fern's Exam") for k in secs) else "Dr. Fern's Exam",
        why=get("What's Going On"),prev=get('Prevention'),src=get('Sources'),treat=get('The Treatment')))
md=lambda s: markdown.markdown(re.sub(r'\(see Case (\d+)\)',lambda m:f'(see [Case {m.group(1)}]({[p for p in pages if p["n"]==int(m.group(1))][0]["slug"] if pages and any(p["n"]==int(m.group(1)) for p in pages) else "#"}.html))',s),extensions=['tables'])
CSS=open('/home/claude/site/style.css').read() if os.path.exists('/home/claude/site/style.css') else ''
DISC='As an Amazon Associate I earn from qualifying purchases.'
def page(title,desc,body,path):
    h=f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)} | Dr. Fern's Plant Clinic</title><meta name="description" content="{html.escape(desc)}">
<link rel="stylesheet" href="style.css"></head><body>
<header><a class="brand" href="index.html">🌿 Dr. Fern's Plant Clinic</a><nav><a href="index.html">Symptoms</a><a href="tools.html">Toolkit</a><a href="about.html">About</a></nav></header>
<p class="disc">{DISC} Links to Amazon on this site are affiliate links.</p>
<main>{body}</main>
<footer><p>{DISC}</p><p>Plant-care information here is general guidance drawn from university extension sources listed on each page. Some houseplants are toxic to pets and children; check before you buy. © 2026 Hai Phong Nguyen. <a href="about.html">About &amp; disclosure</a></p></footer></body></html>'''
    open(os.path.join(OUT,path),'w').write(h)
def toolbox(keys):
    items=''.join(f'<li><a rel="sponsored nofollow" href="{amz(TOOLS[k][1])}">{TOOLS[k][0]}</a> — {TOOLS[k][2]}</li>' for k in keys)
    return f'<aside class="tools"><h3>Tools that help with this one</h3><ul>{items}</ul></aside>'
def bookbox():
    return f'<aside class="book"><img src="cover.jpg" alt="Dr. Fern\'s Plant Clinic book cover" width="120"><div><h3>Want the full step-by-step treatment?</h3><p>The book <b>Dr. Fern\'s Plant Clinic: 20 Houseplant Problems Solved</b> walks through every case with a complete treatment plan, a Symptom Finder and a seasonal care calendar.</p><p><a class="btn" rel="sponsored nofollow" href="{BOOK}">See the book on Amazon</a></p></div></aside>'
for i,p in enumerate(pages):
    first=re.split(r'\n\s*\n',p['why'])[0]
    nav=''
    if i>0: nav+=f'<a href="{pages[i-1]["slug"]}.html">← Case {pages[i-1]["n"]}</a>'
    if i<len(pages)-1: nav+=f'<a href="{pages[i+1]["slug"]}.html">Case {pages[i+1]["n"]} →</a>'
    # first treatment steps: keep first list only, up to 3 items
    steps=re.findall(r'^\d+\. .+$',p['treat'],re.M)[:3]
    body=f'''<article><p class="kicker">Case {p["n"]}</p><h1>{html.escape(p["title"])}</h1>
<h2>At a glance</h2>{md(p["glance"])}
<h2>{html.escape(p["exam_h"])}</h2>{md(p["exam"])}
<h2>What's going on</h2>{md(first)}
<h2>First steps</h2>{md(chr(10).join(steps))}
<p class="more">The full treatment plan (with what to do if these first steps don't work) is in the book.</p>
{toolbox(CASE_TOOLS[p["n"]])}
<h2>Prevention</h2>{md(p["prev"])}
{bookbox()}
<h2>Sources</h2>{md(p["src"])}
<p class="pn">{nav}</p></article>'''
    desc=re.sub(r'<[^>]+>','',md(first))[:155]
    page(p['title'],desc,body,p['slug']+'.html')
# index
parts={'Leaf color':range(1,6),'Roots & soil':range(6,10),'Pests':range(10,15),'Holiday & tricky plants':range(15,18),'Slow decline':range(18,21)}
idx='<section class="hero"><h1>What\'s wrong with my houseplant?</h1><p>Pick the symptom that matches. Each page gives a 60-second exam, the most likely cause and the first things to do, with the university extension sources behind the advice.</p></section>'
for name,r in parts.items():
    idx+=f'<h2>{name}</h2><ul class="cases">'+''.join(f'<li><a href="{p["slug"]}.html"><span>Case {p["n"]}</span> {html.escape(p["title"])}</a></li>' for p in pages if p['n'] in r)+'</ul>'
idx+=bookbox()
page("What's wrong with my houseplant?","Free houseplant problem guide: yellow leaves, brown tips, root rot, fungus gnats, mealybugs, spider mites and more, with extension sources.",idx,'index.html')
# tools
tb='<h1>The Plant Parent Toolkit</h1><p>You do not need much to keep houseplants healthy. Start with your finger (the best moisture meter there is), then add only what solves a problem you actually have. Here is what each tool is good for, and when to skip it.</p>'
for k,(name,q,why) in TOOLS.items():
    used=[p for p in pages if k in CASE_TOOLS[p['n']]]
    tb+=f'<section class="tool"><h2>{name}</h2><p>{why}</p><p class="used">Helps with: '+', '.join(f'<a href="{p["slug"]}.html">{html.escape(p["title"])}</a>' for p in used)+f'</p><p><a class="btn" rel="sponsored nofollow" href="{amz(q)}">Browse {name.lower()} on Amazon</a></p></section>'
page('The Plant Parent Toolkit','The few tools that actually help houseplants: moisture meters, pots with drainage, grow lights, sticky cards and more, and when to skip them.',tb,'tools.html')
ab=f'''<h1>About this site</h1><p>Dr. Fern's Plant Clinic is a free guide to the 20 most common houseplant problems, written by Hai Phong Nguyen as a companion to the book of the same name. The advice is based on university extension services and public garden sources, which are listed on every page.</p>
<h2>How this site makes money</h2><p>{DISC} When you buy through an Amazon link on this site, I may earn a small commission at no extra cost to you. Product links point to Amazon search results for a type of tool, not to a single brand, so you can compare options yourself. I never get paid to recommend a specific product.</p>
<h2>How the content is made</h2><p>The text was written with AI assistance and checked against the sources listed on each page. It is general information, not a substitute for a local extension office or plant clinic. If you have pets or small children, check whether a plant is toxic before you bring it home.</p>
<h2>Privacy</h2><p>This site does not use cookies, ads or trackers of its own. Amazon may use cookies after you click through to amazon.com.</p>'''
page('About & disclosure','About Dr. Fern\'s Plant Clinic, how the site earns money and how the content is made.',ab,'about.html')
shutil.copy('/home/claude/drfern/Dr Ferns Plant Clinic - ebook cover.jpg',OUT+'/cover.jpg')
shutil.copy('/home/claude/site/style.css',OUT+'/style.css')
open(OUT+'/.nojekyll','w').close()
urls=['index.html','tools.html','about.html']+[p['slug']+'.html' for p in pages]
open(OUT+'/sitemap.xml','w').write('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>https://haiphong3737-sudo.github.io/dr-fern/{u}</loc></url>' for u in urls)+'</urlset>')
open(OUT+'/robots.txt','w').write('User-agent: *\nAllow: /\nSitemap: https://haiphong3737-sudo.github.io/dr-fern/sitemap.xml\n')
print(len(pages),'cases')
