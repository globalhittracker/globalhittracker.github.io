#!/usr/bin/env python3
"""Builds the Global Hit Tracker site from the JSON files in data/.

Run:  python3 build.py
Writes index.html and one folder per product (e.g. 2026-topps-chrome-update/index.html).
Edit data/products/<slug>.json, then rebuild. Nothing here needs a server.
"""
import json, os, html, datetime
from urllib.parse import quote_plus

ROOT = os.path.dirname(os.path.abspath(__file__))
E = lambda s: html.escape(str(s if s is not None else ''), quote=True)
site = json.load(open(os.path.join(ROOT, 'data/site.json')))
KIND = {'ebay-listed': 'eBay listing', 'ebay-sold': 'eBay sale', 'social': 'Social post', 'news': 'Report'}
TIER_ORDER = {'rdpa': 0, 'rookie': 1, 'star': 2, 'hof': 3, 'logo': -1}

def safe(u):
    return u if isinstance(u, str) and u.startswith('https://') else ''

def ebay(q, sold=False):
    u = 'https://www.ebay.com/sch/i.html?_nkw=' + quote_plus(q) + ('&LH_Sold=1&LH_Complete=1' if sold else '&_sop=10')
    if site.get('epnCampaignId'):  # eBay Partner Network tracking, once you have a campaign ID
        u += '&mkcid=1&mkrid=711-53200-19255-0&siteid=0&campid=' + quote_plus(site['epnCampaignId']) + '&toolid=10001&mkevt=1'
    return u

def state(h):
    n, r = h.get('copiesSeen', 0), h.get('run', 1)
    if n <= 0: return 'open'
    return 'done' if (r == 0 or n >= r) else 'part'

def fdate(s):
    try: return datetime.date.fromisoformat(s[:10]).strftime('%b %-d, %Y')
    except Exception: return s or ''

def page(title, desc, path, body):
    url = site['url'].rstrip('/') + '/' + path
    depth = '../' * path.count('/')
    affil = ('<p>Some eBay links are affiliate links; we may earn a small commission if you buy after clicking, at no cost to you.</p>'
             if site.get('epnCampaignId') else '')
    report = (f'<p>Pulled a card on our lists? Email a link to the listing or post: {E(site["reportEmail"])}</p>'
              if site.get('reportEmail') else '')
    return f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{E(url)}">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{E(url)}"><meta property="og:type" content="website">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@600;800&family=Barlow:wght@400;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{depth}assets/style.css">
</head><body>
<header class="nav"><div class="wrap"><a class="brand" href="{depth or './'}"><i></i>{E(site["name"])}</a>
<nav><a href="{depth}#products">Products</a><a href="{depth}#how">How it works</a></nav></div></header>
{body}
<footer><div class="wrap">
<p>{E(site["name"])} is an independent fan project. It is not affiliated with, endorsed by or sponsored by Topps, Fanatics, MLB or any player. Product and player names are used only to identify the cards being tracked.</p>
<p>"Not seen yet" means we haven't found a photo-backed listing, post or report. It does not mean the card is still in packs.</p>
{affil}{report}
</div></footer>
<script src="{depth}assets/app.js" defer></script>
</body></html>'''

def wall(hits, link_prefix='', tag='a'):
    out = []
    for h in sorted(hits, key=lambda h: (TIER_ORDER.get(h['tier'], 9), h.get('rank', 99))):
        s = state(h)
        cls = s + (' one' if h.get('run') == 1 else '')
        label = f"{h['player']} · {h['card']} · " + ('not seen yet' if s == 'open' else 'surfaced')
        if tag == 'a':
            out.append(f'<a class="{cls}" href="{link_prefix}#{E(h["id"])}" title="{E(label)}" aria-label="{E(label)}"></a>')
        else:
            out.append(f'<i class="{cls}"></i>')
    return ''.join(out)

def counts(p):
    hits = p['hits']
    surf = sum(state(h) != 'open' for h in hits)
    rd = [h for h in hits if h['tier'] == 'rdpa']
    return surf, len(hits), sum(state(h) != 'open' for h in rd), len(rd)

def slab(h, prefix):
    s, n, r = state(h), h.get('copiesSeen', 0), h.get('run', 1)
    one = r == 1
    if s == 'open': pill = '<span class="pill">Not seen yet</span>'
    elif r == 0: pill = '<span class="pill done">Seen</span>'
    elif s == 'done': pill = f'<span class="pill {"one" if one else "done"}">{"Pulled" if one else f"All {r} surfaced"}</span>'
    else: pill = f'<span class="pill part">{n} of {r} seen</span>'
    sg = ''
    for x in sorted(h.get('sightings', []), key=lambda x: x.get('date', ''), reverse=True)[:4]:
        u = safe(x.get('url'))
        k = E(KIND.get(x.get('kind'), x.get('kind', 'Link')))
        lead = f'<a href="{E(u)}" rel="nofollow noopener" target="_blank">{k}</a>' if u else k
        note = f'<br><small>{E(x["note"])}</small>' if x.get('note') else ''
        sg += f'<li>{lead} <small>{E(fdate(x.get("date")))}</small>{note}</li>'
    q = prefix + ' ' + h.get('q', h['player'])
    qq = quote_plus(q)
    links = [('eBay', ebay(q)), ('eBay sold', ebay(q, True)),
             ('X', f'https://x.com/search?q={qq}&f=live'),
             ('Reddit', f'https://www.reddit.com/search/?q={qq}&sort=new'),
             ('YouTube', f'https://www.youtube.com/results?search_query={qq}&sp=CAI%253D'),
             ('Whatnot', f'https://www.whatnot.com/search?query={qq}')]
    la = ''.join(f'<a href="{E(u)}" rel="nofollow noopener" target="_blank">{t}</a>' for t, u in links)
    text = f"{h['player']} {h['card']} {h.get('code','')} {h.get('team','')}".lower()
    run = '1/1' if one else ('SSP' if r == 0 else f'/{r}')
    return (f'<article class="slab" id="{E(h["id"])}" data-tier="{E(h["tier"])}" data-state="{s}" data-text="{E(text)}">'
            f'<div class="lab"><b>{E(h.get("code",""))}</b><span>{E(h.get("team",""))}</span><b>{run}</b></div>'
            f'<div class="body"><h3>{E(h["player"])}</h3><p class="card">{E(h["card"])}</p>{pill}'
            f'{"<ul class=sight>"+sg+"</ul>" if sg else ""}</div><div class="links">{la}</div></article>')

def product_page(p):
    surf, tot, rs, rt = counts(p)
    hits = [h for h in p['hits'] if not (h['tier'] == 'rdpa' and h.get('sub') == 'other')]
    hits.sort(key=lambda h: (TIER_ORDER.get(h['tier'], 9), h.get('rank', 99)))
    rdall = sorted([h for h in p['hits'] if h['tier'] == 'rdpa'], key=lambda h: (h.get('team', ''), h['player']))
    def rdrow(h):
        s = state(h)
        src = ''
        if h.get('sightings'):
            x = sorted(h['sightings'], key=lambda x: x.get('date', ''))[-1]
            u = safe(x.get('url'))
            src = f'<a href="{E(u)}" rel="nofollow noopener" target="_blank">{E(fdate(x.get("date")))}</a>' if u else E(fdate(x.get('date')))
        status = '<span class="pill one">Pulled</span>' if s != 'open' else '<span class="muted">Not seen yet</span>'
        rid = f' id="{E(h["id"])}"' if h.get('sub') == 'other' else ''
        return (f'<tr{rid} data-state="{s}"><td>{E(h["player"])}</td><td>{E(h["team"])}</td>'
                f'<td>{E(h["code"])}</td><td>{status}</td><td class="d">{src}</td></tr>')
    rdrows = ''.join(rdrow(h) for h in rdall)
    rdfound = sum(state(h) != 'open' for h in rdall)
    tiers = ''.join(f'<button data-t="{k}" aria-pressed="false">{E(v)}</button>' for k, v in p['tiers'].items())
    pulls = sorted(p.get('pulls', []), key=lambda x: x.get('date', ''), reverse=True)
    prow = ''.join(
        f'<tr><td>{E(x["card"])}</td><td>' + (f'<a href="{E(safe(x["url"]))}" rel="nofollow noopener" target="_blank">{E(x.get("source","link"))}</a>' if safe(x.get('url')) else E(x.get('source', ''))) +
        f'</td><td class="d">{E(fdate(x.get("date")))}</td></tr>' for x in pulls) or '<tr><td colspan="3" class="muted">Nothing yet.</td></tr>'
    last = p.get('lastScan', '')
    ones = [h for h in p['hits'] if h.get('run', 1) == 1]
    onesurf, onetot = sum(state(h) != 'open' for h in ones), len(ones)
    rdsection = (f'''<section class="band" id="all-debut-patches" style="border-top:1px solid var(--line)"><div class="wrap">
 <h2 style="font-size:30px;margin-bottom:6px">All {len(rdall)} {E(p.get("patchNoun","debut patches"))}</h2>
 <p class="muted" style="margin:0 0 14px">{rdfound} known pulled. Sorted by team; the date links to the source.</p>
 <label class="chk"><input type="checkbox" id="rdOnly"> Show pulled only</label>
 <div class="scroll"><table class="rd stack" id="rdTable"><thead><tr><th>Player</th><th>Team</th><th>Card</th><th>Status</th><th>Seen</th></tr></thead><tbody>{rdrows}</tbody></table></div>
</div></section>
''' if rdall else '')
    body = f'''<main>
<section class="band"><div class="wrap">
 <div class="top"><div>
  <p class="tag">Released {E(fdate(p["release"]))}</p>
  <h1>{E(p["name"])}</h1>
  <p class="sub">{E(p["about"])}</p>
 </div><div class="stats">
  <div class="stat"><b>{surf}/{tot}</b><span>hits surfaced</span></div>
  {f'<div class="stat"><b>{rs}/{rt}</b><span>{E(p.get("patchShort","debut patches"))} pulled</span></div>' if rt else f'<div class="stat"><b>{onesurf}/{onetot}</b><span>1/1s surfaced</span></div>'}
  <div class="stat"><b class="sm"><time datetime="{E(last)}" data-local>{E(fdate(last))}</time></b><span>last checked</span></div>
 </div></div>
 <div class="wall" id="wall" aria-label="Every tracked hit">{wall(p["hits"])}</div>
 <div class="legend"><span style="--k:var(--panel)">not seen yet</span><span style="--k:var(--blue)">some copies seen</span><span style="--k:var(--gold)">1/1 surfaced</span><span style="--k:var(--red)">all copies surfaced</span></div>
 <p class="muted" style="margin-top:14px">{E(p.get("summary",""))}</p>
</div></section>
<div class="bar"><div class="wrap">
 <div class="seg" id="tiers"><button data-t="all" aria-pressed="true">All</button>{tiers}</div>
 <select id="fStat" aria-label="Status"><option value="">Any status</option><option value="open">Not seen yet</option><option value="seen">Seen</option></select>
 <input id="fQ" type="search" placeholder="Search player or card" aria-label="Search">
</div></div>
<section class="band"><div class="wrap">
 <div class="grid" id="grid">{"".join(slab(h, p["searchPrefix"]) for h in hits)}</div>
 <p class="empty" id="noMatch" hidden>No cards match these filters.</p>
</div></section>
{rdsection}<section class="band" style="border-top:1px solid var(--line)"><div class="wrap two">
 <div><h2>Other big pulls from this product</h2>
  <table class="stack"><thead><tr><th>Card</th><th>Source</th><th>Date</th></tr></thead><tbody>{prow}</tbody></table></div>
 <div><h2>How this page updates</h2>
  <p class="muted">Every day we search eBay listings, public posts on X, Instagram, Reddit and YouTube, and hobby pull trackers for each card on this page. A card counts as surfaced only once there's a link to a listing, a post with a photo, or a named report. Redemptions count.</p>
  <p class="muted">Each card has one-tap searches so you can check for yourself.</p></div>
</div></section>
</main>'''
    desc = f"Live tracker of which top hits from {p['name']} have been pulled: {surf} of {tot} tracked cards surfaced" + (f", including {rs} of {rt} {p.get('patchNoun','debut patch autos')}." if rt else ", from 1/1 Gold Rainbow Foilboard and SuperFractor autos to Red /5 and Black /10.")
    title = f"{p['short']} pull tracker: debut patches & 1/1s" if rt else f"{p['short']} pull tracker: 1/1s and low-numbered autos"
    return page(f"{title} | {site['name']}", desc, p['slug'] + '/', body)

def home(products):
    cards, feed = '', []
    for p in products:
        surf, tot, rs, rt = counts(p)
        pct = round(100 * surf / tot) if tot else 0
        cards += (f'<a class="prod" href="{E(p["slug"])}/"><span class="tag">{E(p["sport"])} · released {E(fdate(p["release"]))}</span>'
                  f'<h3>{E(p["name"])}</h3><div class="wall" aria-hidden="true">{wall(p["hits"], tag="i")}</div>'
                  f'<div class="meter"><i style="width:{pct}%"></i></div>'
                  f'<span class="muted">{surf} of {tot} tracked hits surfaced' + (f' · {rs} of {rt} {E(p.get("patchShort","debut patches"))} pulled' if rt else '') + '</span></a>')
        for h in p['hits']:
            for x in h.get('sightings', []):
                feed.append((x.get('date', ''), f"{h['player']}: {h['card']}", p['short'], f"{p['slug']}/#{h['id']}", True))
        for x in p.get('pulls', []):
            feed.append((x.get('date', ''), x['card'], p['short'], safe(x.get('url')), False))
    feed.sort(key=lambda r: r[0], reverse=True)
    rows = ''.join(
        f'<tr><td>' + (f'<a href="{E(u)}"' + ('' if internal else ' rel="nofollow noopener" target="_blank"') + f'>{E(c)}</a>' if u else E(c)) +
        f'</td><td>{E(pr)}</td><td class="d">{E(fdate(d))}</td></tr>' for d, c, pr, u, internal in feed[:15]) \
        or '<tr><td colspan="3" class="muted">Nothing yet.</td></tr>'
    body = f'''<main>
<section class="band"><div class="wrap">
 <h1 style="font-size:clamp(36px,5.5vw,56px);max-width:18ch">The Biggest Hits from the Biggest Products</h1>
 <p class="sub">We track the top hits in new card releases — debut patch autos, SuperFractors and low-numbered autos of the top rookies and Hall of Famers — and mark each one the moment it shows up on eBay or social media, with a link to the proof.</p>
</div></section>
<section class="band" id="products" style="padding-top:0"><div class="wrap">
 <h2 style="font-size:30px;margin-bottom:14px">Products we're tracking</h2>
 <div class="prods">{cards}</div>
</div></section>
<section class="band" style="border-top:1px solid var(--line)"><div class="wrap two">
 <div><h2>Latest finds</h2>
  <table class="stack"><thead><tr><th>Card</th><th>Product</th><th>Date</th></tr></thead><tbody>{rows}</tbody></table></div>
 <div id="how"><h2>How it works</h2>
  <p class="muted">For each product we pick the chase cards collectors care about most. Every day we search eBay listings and sales, public posts on X, Instagram, Reddit and YouTube, and hobby pull trackers.</p>
  <p class="muted">A card only counts once there's a listing, a post with a photo, or a named report, and every find links to its source. "Not seen yet" means just that: it may have been pulled quietly.</p></div>
</div></section>
</main>'''
    return page(f"{site['name']}: which 1/1s and debut patches have been pulled",
                'Track which debut patch autos, SuperFractors and low-numbered autos have been pulled from new card releases, with links to every eBay listing and post.', '', body)

def main():
    products = [json.load(open(os.path.join(ROOT, 'data/products', s + '.json'))) for s in site['products']]
    for p in products:
        os.makedirs(os.path.join(ROOT, p['slug']), exist_ok=True)
        open(os.path.join(ROOT, p['slug'], 'index.html'), 'w').write(product_page(p))
    open(os.path.join(ROOT, 'index.html'), 'w').write(home(products))
    base = site['url'].rstrip('/')
    urls = [base + '/'] + [f"{base}/{p['slug']}/" for p in products]
    open(os.path.join(ROOT, 'sitemap.xml'), 'w').write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        + ''.join(f'<url><loc>{E(u)}</loc></url>' for u in urls) + '</urlset>\n')
    open(os.path.join(ROOT, 'robots.txt'), 'w').write(f'User-agent: *\nAllow: /\nSitemap: {base}/sitemap.xml\n')
    print('Built', len(products), 'product page(s)')

if __name__ == '__main__':
    main()
