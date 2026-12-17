# -*- coding: utf-8 -*-
import html as html_mod
import os, re, sys, json, shutil, glob, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from content import *

HERE = os.path.dirname(os.path.abspath(__file__))
STAGING = '--live' not in sys.argv
for _a in sys.argv:
    if _a.startswith('--domain='): DOMAIN = _a.split('=',1)[1].rstrip('/')
GSC_CODE = next((a.split('=',1)[1] for a in sys.argv if a.startswith('--gsc=')), '')  # google-site-verification content value
OUT = '/home/claude/site'
V = '17'
esc = html.escape
SVC = {s['id']: s for s in SERVICES}
warnings = []

def img(key, sizes='(max-width:1000px) 100vw, 45vw', eager=False, defer=False, cls=''):
    w, h = DIMS[key]
    small = min(w, 640)
    mid = f'/img/{key}-960.webp 960w, ' if w > 1000 else ''
    srcset = f'/img/{key}-640.webp {small}w, {mid}/img/{key}.webp {w}w'
    c = f' class="{cls}"' if cls else ''
    if defer:
        return f'<img{c} data-src="/img/{key}.webp" data-srcset="{srcset}" sizes="{sizes}" alt="{esc(ALT[key])}" width="{w}" height="{h}" decoding="async">'
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return f'<img{c} src="/img/{key}.webp" srcset="{srcset}" sizes="{sizes}" alt="{esc(ALT[key])}" width="{w}" height="{h}" {load} decoding="async">'

BUSINESS = {
  "@type": "Plumber", "@id": DOMAIN + "/#business", "name": "Reliable Source Plumbing & Drains Ltd.",
  "legalName": "Reliable Source Plumbing and Drains LTD", "url": DOMAIN + "/", "telephone": "+1-289-233-7221", "email": EMAIL,
  "image": DOMAIN + "/img/van-casa-loma.webp", "logo": DOMAIN + "/logo.svg", "priceRange": "$$", "foundingDate": "2020",
  "address": {"@type": "PostalAddress", "streetAddress": "554 Caledonia Rd", "addressLocality": "York", "addressRegion": "ON", "postalCode": "M6E 4V4", "addressCountry": "CA"},
  "openingHoursSpecification": {"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"], "opens": "00:00", "closes": "23:59"},
  "areaServed": [{"@type": "City", "name": a} for a in AREAS if a != 'Mimico'],
  "sameAs": ["https://www.facebook.com/reliablesourceplumbing", "https://www.instagram.com/reliablesourceplumbing"],
  "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Plumbing and drain services", "itemListElement": [
      {"@type": "Offer", "itemOffered": {"@type": "Service", "name": s['name'], "url": f"{DOMAIN}/services/{s['slug']}/"}} for s in SERVICES]},
}
BUSINESS_REF = {"@type": "Plumber", "@id": DOMAIN + "/#business", "name": "Reliable Source Plumbing & Drains Ltd.", "url": DOMAIN + "/", "telephone": "+1-289-233-7221",
  "address": BUSINESS["address"], "image": BUSINESS["image"], "priceRange": "$$"}

def crumbs_schema(trail):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": DOMAIN + u} for i, (n, u) in enumerate(trail)]}

def faq_schema(faqs):
    return {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}

def head(title, desc, path, graph, og_image='van-casa-loma', og_type='website', extra='', noindex=False):
    t = html.unescape(title)
    if len(t) > 62: warnings.append(f'title {len(t)}: {path}')
    if len(desc) > 162: warnings.append(f'desc {len(desc)}: {path}')
    robots = 'noindex, nofollow' if STAGING else ('noindex, follow' if noindex else 'index, follow, max-image-preview:large, max-snippet:-1')
    if GSC_CODE: extra = f'<meta name="google-site-verification" content="{esc(GSC_CODE)}">\n' + extra
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, separators=(',', ':'))
    return f'''<!DOCTYPE html>
<html lang="en-CA">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(t)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{DOMAIN}{path}">
<meta name="robots" content="{robots}">
<meta name="theme-color" content="#0C2F35">
<meta name="geo.region" content="CA-ON">
<meta name="geo.placename" content="Toronto">
<meta property="og:type" content="{og_type}">
<meta property="og:locale" content="en_CA">
<meta property="og:site_name" content="Reliable Source Plumbing &amp; Drains">
<meta property="og:title" content="{esc(t)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{DOMAIN}{path}">
<meta property="og:image" content="{DOMAIN}/img/{og_image}.webp">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/logo.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Barlow:wght@300;400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/site.css?v={V}">
<script>if(!window.matchMedia('(prefers-reduced-motion: reduce)').matches&&!(window.top!==window&&/[?&]edit=/.test(location.search))){{document.documentElement.className='anim';}}try{{if(localStorage.getItem('rs-theme')==='light')document.documentElement.classList.add('light');}}catch(e){{}}</script>
<script type="application/ld+json">{ld}</script>
{extra}</head>
<body>
<a class="skip" href="#main">Skip to content</a>
'''

def header():
    subs = ''.join(f'<li><a href="/services/{s["slug"]}/">{esc(s["name"])}</a></li>' for s in SERVICES)
    locs = ''.join(f'<li><a href="/{l["slug"]}/">Plumber {l["name"]}</a></li>' for l in LOCATIONS)
    return f'''<header class="site" id="top">
  <div class="wrap">
    <a class="brand" href="/" aria-label="Reliable Source Plumbing &amp; Drains, home">
      <img src="/logo.svg" width="46" height="49" alt="Reliable Source Plumbing &amp; Drains logo">
      <b>Reliable Source</b>
    </a>
    <nav class="main" id="nav" aria-label="Main">
      <ul>
        <li><a href="/services/">Services</a><ul class="sub">{subs}</ul></li>
        <li><a href="/service-areas/">Locations</a><ul class="sub">{locs}<li><a href="/service-areas/">All service areas</a></li></ul></li>
        <li><a href="/about-us/">About</a></li>
        <li><a href="/certifications/">Certifications</a></li>
        <li><a href="/blogs/">Blog</a></li>
        <li><a href="/contact/">Contact</a></li>
      </ul>
    </nav>
    <div class="head-r">
      <a class="tel" href="tel:{TEL}">{PHONE}</a>
      <a class="acct-link" href="/account/" aria-label="My account" title="My account"><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><circle cx="12" cy="8" r="4.2" fill="none" stroke="currentColor" stroke-width="2"/><path d="M3.5 20.5c1.2-4 4.5-6 8.5-6s7.300 2 8.5 6" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg></a>
      <a class="btn btn-gold" href="/estimate/">Free estimate</a>
      <button class="theme-btn" type="button" data-theme aria-label="Switch to the light theme" title="Light / dark theme"><svg class="sun" viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><circle cx="12" cy="12" r="4.2" fill="currentColor"/><g stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M12 2.5v2.6M12 18.9v2.6M2.5 12h2.6M18.9 12h2.6M5.3 5.3l1.8 1.8M16.9 16.9l1.8 1.8M5.3 18.7l1.8-1.8M16.9 7.1l1.8-1.8"/></g></svg><svg class="moon" viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path fill="currentColor" d="M20.3 14.6A8.6 8.6 0 0 1 9.4 3.7a8.6 8.6 0 1 0 10.9 10.9z"/></svg></button>
      <button class="menu-btn" aria-expanded="false" aria-controls="nav">Menu</button>
    </div>
  </div>
</header>
'''

def footer(scripts=''):
    sv = ''.join(f'<li><a href="/services/{s["slug"]}/">{esc(s["name"])}</a></li>' for s in SERVICES)
    lo = ''.join(f'<li><a href="/{l["slug"]}/">Plumber {l["name"]}</a></li>' for l in LOCATIONS)
    return f'''<footer>
  <div class="wrap">
    <div class="cols">
      <div>
        <div class="f-brand">Reliable Source<br>Plumbing &amp; Drains Ltd.</div>
        <address>554 Caledonia Rd, York, ON M6E 4V4<br><a href="tel:{TEL}">{PHONE}</a><br><a href="mailto:{EMAIL}">{EMAIL}</a><br>Open 24 hours, 7 days a week</address>
      </div>
      <div><h3>Services</h3><ul>{sv}</ul></div>
      <div><h3>Locations</h3><ul>{lo}<li><a href="/service-areas/">All service areas</a></li></ul></div>
      <div><h3>Company</h3><ul>
        <li><a href="/about-us/">About Us</a></li>
        <li><a href="/certifications/">Certifications</a></li>
        <li><a href="/estimate/">Price Estimator</a></li>
        <li><a href="/blogs/">Blog</a></li>
        <li><a href="/contact/">Contact</a></li>
        <li><a href="https://www.facebook.com/reliablesourceplumbing" rel="noopener">Facebook</a></li>
        <li><a href="https://www.instagram.com/reliablesourceplumbing" rel="noopener">Instagram</a></li>
      </ul></div>
    </div>
    <div class="legal"><span>© 2026 Reliable Source Plumbing and Drains LTD.</span><span>City of Toronto Licence T94-5410854 · WSIB compliant</span></div>
  </div>
</footer>
<div class="callbar"><a href="tel:{TEL}">Call {PHONE}</a><a href="/estimate/">Free estimate</a></div>
<script src="/assets/site.js?v={V}" defer></script>
{scripts}</body>
</html>
'''

def crumbs(trail):
    li = ''.join(f'<li><a href="{u}">{esc(n)}</a></li>' if i < len(trail) - 1 else f'<li aria-current="page">{esc(n)}</li>' for i, (n, u) in enumerate(trail))
    return f'<nav aria-label="Breadcrumb"><ol class="crumbs">{li}</ol></nav>'

def page_hero(trail, label, h1, lede, image=None, cta=None, facts=None):
    fig = f'<figure class="rv in">{img(image, eager=True)}</figure>' if image else ''
    cta = cta or f'<a class="btn btn-gold" href="tel:{TEL}">Call {PHONE}</a><a class="btn btn-line" href="/estimate/">Get an estimate</a>'
    fx = ('<ul class="facts">' + ''.join(f'<li>{f}</li>' for f in facts) + '</ul>') if facts else ''
    return f'''<section class="page-hero wrapfx{'' if image else ' plain'}" style="padding-bottom:84px">
  <div class="wrap">
    <div>
      {crumbs(trail)}
      <span class="label" style="display:block;margin-top:26px">{label}</span>
      <h1 data-split data-load>{h1}</h1>
      <p class="lede">{lede}</p>
      <div class="cta">{cta}</div>
      {fx}
    </div>
    {fig}
  </div>
</section>
'''

def faq_block(faqs, title='Common <em>questions</em>', cls='faq'):
    items = ''.join(f'<details{" open" if i == 0 else ""}><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for i, (q, a) in enumerate(faqs))
    return f'''<section class="{cls}" aria-label="Frequently asked questions">
  <div class="wrap">
    <div><span class="label rv">FAQ</span><h2 data-split style="margin-top:20px">{title}</h2>
    <p class="rv" style="color:var(--muted);margin-top:18px">Something else? We answer 24 hours at <a href="tel:{TEL}">{PHONE}</a>.</p></div>
    <div class="rv">{items}</div>
  </div>
</section>
'''

def band(title, text, est='/estimate/'):
    return f'''<section class="band wrapfx">
  <div class="wrap">
    <div><h2 data-split>{title}</h2><p>{text}</p></div>
    <div class="cta"><a class="btn btn-gold" href="tel:{TEL}">Call {PHONE}</a><a class="btn btn-line" href="{est}">Get an estimate</a></div>
  </div>
</section>
'''

def prices_block(est):
    return f'''<section class="dark" aria-label="Pricing">
  <div class="wrap">
    <div class="head"><span class="label rv">Upfront pricing</span><h2 data-split>You know the price <em>before</em> we start</h2><p class="rv">The fees are published, and the repair price is agreed with you before any work begins.</p></div>
    <div class="prices four">
      <div class="price rv" style="--d:0"><b>$100</b><strong>Diagnosis fee</strong><span>A licensed plumber finds the real cause.</span></div>
      <div class="price rv" style="--d:1"><b>$250</b><strong>After-hours fee</strong><span>Quoted on the phone before we head out.</span></div>
      <div class="price rv" style="--d:2"><b>$0</b><strong>Estimates</strong><span>Free and no-obligation.</span></div>
      <div class="price rv" style="--d:3"><b>1 yr</b><strong>Warranty</strong><span>On all repairs we complete.</span></div>
    </div>
    <p class="rv" style="margin-top:40px"><a class="btn btn-gold" href="{est}">Build your estimate</a></p>
  </div>
</section>
'''

def service_cards(items, start=1):
    return '<div class="cards">' + ''.join(
        f'<a class="card rv" href="/services/{s["slug"]}/"><span class="n">{SERVICES.index(s)+1:02d}</span><h3>{esc(s["name"])}</h3><p>{esc(s["card"])}</p></a>' for s in items) + '</div>'

def steps_block(steps, label, title, text=''):
    it = ''.join(f'<div class="step rv" style="--d:{i}"><span class="n">{i+1:02d}</span><div class="rule"></div><h3>{esc(t)}</h3><p>{esc(p)}</p></div>' for i, (t, p) in enumerate(steps))
    tx = f'<p class="rv">{text}</p>' if text else ''
    return f'''<section aria-label="Process">
  <div class="wrap">
    <div class="head"><span class="label rv">{label}</span><h2 data-split>{title}</h2>{tx}</div>
    <div class="steps">{it}</div>
  </div>
</section>
'''

def ticks(items):
    return '<ul class="ticks rv">' + ''.join(f'<li>{esc(i)}</li>' for i in items) + '</ul>'

def gallery(keys, label='Recent work', title='From <em>the job site</em>'):
    ph = ''.join(f'<figure class="photo rv" style="--d:{i}">{img(k, "(max-width:1000px) 50vw, 30vw")}</figure>' for i, k in enumerate(keys))
    return f'''<section style="background:var(--cream-2)" aria-label="Photos">
  <div class="wrap">
    <div class="head"><span class="label rv">{label}</span><h2 data-split>{title}</h2></div>
    <div class="gallery">{ph}</div>
  </div>
</section>
'''

# ---- website editor: mark the text and pictures inside <main> that the admin panel may change ----
EDIT_BASE = {}
_INLINE = r'(?:strong|b|em|i|a|br|span|small|sup|sub)'
_LEAF = re.compile(r'<(h1|h2|h3|h4|p|li|figcaption|summary|blockquote|dt|dd|td|th)((?:\s[^<>]*)?)>((?:(?!<(?!/?' + _INLINE + r'\b))[\s\S])*?)</\1>')
def mark_editable(path, html):
    a = html.find('<main'); b = html.rfind('</main>')
    if a < 0 or b < 0: return html
    head, main, tail = html[:a], html[a:b], html[b:]
    page = {'text': {}, 'img': {}, 'tag': {}, 'link': {}}; seen = {}
    skip = [(m.start(), m.end()) for m in re.finditer(r'<(form|script|svg|template|select|noscript)\b[\s\S]*?</\1>', main)]
    def inside(pos): return any(x <= pos < y for x, y in skip)
    def key(kind, val):
        k = hashlib.sha1((path + '|' + kind + '|' + val).encode()).hexdigest()[:10]; n = seen.get(k, 0); seen[k] = n + 1
        return k if not n else f'{k}{n}'
    def text(m):
        tag, attrs, inner = m.group(1), m.group(2) or '', m.group(3)
        if inside(m.start()) or 'data-noedit' in attrs or ' id="' in attrs or not re.sub(r'<[^>]+>|&nbsp;|\s', '', inner): return m.group(0)
        k = key(tag, inner); page['text'][k] = inner.strip(); page['tag'][k] = tag
        return f'<{tag}{attrs} data-e="{k}"><!--e:{k}-->{inner.strip()}<!--/e:{k}--></{tag}>'
    main = _LEAF.sub(text, main)
    def button(m):
        attrs, inner = m.group(1), m.group(2); href = re.search(r'\shref="([^"]*)"', attrs)
        if inside(m.start()) or 'data-e=' in attrs or not href or not inner.strip(): return m.group(0)
        k = key('a', inner + href.group(1)); page['text'][k] = inner.strip(); page['tag'][k] = 'a'; page['link'][k] = html_mod.unescape(href.group(1))
        return f'<a{attrs} data-e="{k}"><!--e:{k}-->{inner.strip()}<!--/e:{k}--></a>'
    main = re.sub(r'<a((?=[^>]*\sclass="[^"]*\bbtn\b)[^>]*)>([^<>]*)</a>', button, main)
    skip = [(m.start(), m.end()) for m in re.finditer(r'<(form|script|svg|template|noscript)\b[\s\S]*?</\1>', main)]
    def image(m):
        tag = m.group(0); src = re.search(r'\s(?:data-)?src="(/img/[^"]+)"', tag)
        if inside(m.start()) or not src: return tag
        k = key('img', src.group(1)); g = lambda n: (re.search(r'\s%s="([^"]*)"' % n, tag) or [None, ''])[1]
        page['img'][k] = {'src': src.group(1), 'alt': html_mod.unescape(g('alt')), 'w': g('width'), 'h': g('height')}
        return tag[:4] + f' data-ei="{k}"' + tag[4:]
    main = re.sub(r'<img\b[^>]*>', image, main)
    t = re.search(r'<title>([\s\S]*?)</title>', head); d = re.search(r'<meta name="description" content="([^"]*)"', head)
    page['title'] = html_mod.unescape(t.group(1)) if t else ''; page['desc'] = html_mod.unescape(d.group(1)) if d else ''
    EDIT_BASE[path] = page
    return head + main + tail

def write(path, content):
    if path.endswith('/') and path != '/estimate/': content = mark_editable(path, content)
    p = OUT + path
    if path.endswith('/'): p += 'index.html'
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='utf-8').write(content)

PAGES = []  # (path, priority)

# ---------------------------------------------------------------- services
def build_service(s):
    path = f'/services/{s["slug"]}/'
    trail = [('Home', '/'), ('Services', '/services/'), (s['name'], path)]
    est = f'/estimate/?service={s["id"]}'
    graph = [BUSINESS_REF, crumbs_schema(trail), faq_schema(s['faqs']),
             {"@type": "Service", "name": s['name'], "serviceType": s['name'], "description": s['meta'], "url": DOMAIN + path,
              "provider": {"@id": DOMAIN + "/#business"}, "areaServed": [{"@type": "City", "name": a} for a in AREAS[:6]]}]
    n = SERVICES.index(s) + 1
    intro = ''.join(f'<p class="rv">{esc(p)}</p>' for p in s['intro'])
    others = [x for x in SERVICES if x is not s]
    rel = (others[n - 1:] + others[:n - 1])[:3]
    body = head(s['title'], s['meta'], path, graph, og_image=s['imgs'][0]) + header() + '<main id="main">\n' + page_hero(
        trail, f'Service {n:02d} of 07', s['h1'], esc(s['lede']), s['imgs'][0],
        cta=f'<a class="btn btn-gold" href="tel:{TEL}">Call {PHONE}</a><a class="btn btn-line" href="{est}">Get an estimate</a>',
        facts=['Licensed &amp; insured', '1-year warranty', 'Upfront pricing', '24 hr service'])
    body += f'''<section aria-label="About this service">
  <div class="wrap split">
    <div class="prose"><span class="label rv">{esc(s['name'])}</span><h2 data-split style="margin-top:18px">How it <em>works</em></h2>{intro}</div>
    <div><h3 class="rv" style="margin-bottom:22px">{esc(s['signs_h'])}</h3>{ticks(s['signs'])}</div>
  </div>
</section>
<section class="teal" aria-label="What is included">
  <div class="wrap two">
    <div><span class="label rv">Scope</span><h2 data-split style="margin:18px 0 30px">{esc(s['incl_h'])}</h2>{ticks(s['incl'])}</div>
    <figure class="photo tall rv">{img(s['imgs'][1])}</figure>
  </div>
</section>
'''
    body += steps_block(s['steps'], 'Our process', 'Step by <em>step</em>')
    body += gallery(s['imgs'][1:4] if len(s['imgs']) >= 4 else s['imgs'][:3])
    body += prices_block(est)
    body += faq_block(s['faqs'], f'{esc(s["short"])} <em>questions</em>')
    body += f'''<section aria-label="Other services" style="padding-top:0">
  <div class="wrap">
    <div class="head"><span class="label rv">More services</span><h2 data-split>Also from <em>Reliable Source</em></h2></div>
    {service_cards(rel)}
  </div>
</section>
'''
    rp = {'drain': 1, 'hydro': 1, 'rough': 2, 'custom': 2, 'emergency': 0, 'camera': 0, 'backflow': 0}[s['id']]
    body += f'<section style="padding-top:0" aria-label="Related article"><div class="wrap"><div class="head" style="margin-bottom:34px"><span class="label rv">From the blog</span></div><div class="post-grid" style="grid-template-columns:1fr">{post_card(POSTS[rp], True, tag="h3")}</div></div></section>\n'
    body += areas_strip(f'{esc(s["short"])} <em>near you</em>')
    body += band(f'Need {esc(s["short"]).lower() if s["id"] not in ("emergency",) else "a plumber"} <em>today?</em>'.replace('24 hr emergency', 'a plumber'), 'We answer at any hour, and you approve the price before work starts.', est)
    body += '</main>\n' + footer()
    write(path, body); PAGES.append((path, '0.9'))

def build_services_index():
    path = '/services/'
    trail = [('Home', '/'), ('Services', path)]
    graph = [BUSINESS, crumbs_schema(trail)]
    rows = ''.join(f'<a class="row{" urgent" if s["id"]=="emergency" else ""} rv" href="/services/{s["slug"]}/"><span class="n">{i+1:02d}</span><h3>{esc(s["name"])}</h3><p>{esc(s["card"])}</p><span class="arr" aria-hidden="true">→</span></a>' for i, s in enumerate(SERVICES))
    body = head('Plumbing & Drain Services Toronto | Reliable Source', 'Plumbing and drain services in Toronto: drain snaking, camera and locating, hydro-jetting, rough-ins, custom homes, backflow testing and 24 hr emergencies.', path, graph) + header() + '<main id="main">\n'
    body += page_hero(trail, 'Services', 'Plumbing <em>&amp;</em> Drain Services', 'One licensed Toronto crew for drains, new builds and emergencies. Pick a service to see how it works, what it covers and how it is priced.', 'rough-crew',
                      facts=['Residential', 'Commercial', 'High-rise'])
    body += f'<section aria-label="All services"><div class="wrap"><div class="rows">{rows}</div></div></section>\n'
    body += '''<section style="padding-top:0" aria-label="About our plumbing services"><div class="wrap split">
  <div class="prose"><span class="label rv">Residential and commercial</span><h2 data-split style="margin-top:18px">One crew for drains, <em>new builds and emergencies</em></h2>
    <p class="rv">Most plumbing problems start in the drain. We clear clogged drains by snaking, find the cause with a sewer camera inspection, and wash out grease, scale and roots by hydro jetting. If a pipe has failed, we locate the exact spot before anything is dug up.</p>
    <p class="rv">For builders and homeowners we do plumbing rough-ins and finishing on renovations, additions and custom homes. For commercial and multi-residential buildings we provide scheduled drain cleaning and annual backflow prevention testing.</p>
    <p class="rv">Every job starts the same way: a licensed plumber diagnoses the problem on site, and you approve an upfront price before work begins. Emergency plumbing is available 24 hours a day across Toronto and the GTA.</p></div>
  <div><h3 class="rv" style="margin-bottom:20px">Who we work for</h3>''' + ticks(['Homeowners and tenants', 'Custom home builders and renovators', 'Restaurants and commercial kitchens', 'Property managers and condo boards', 'Retail, office and industrial buildings']) + '''</div>
</div></section>
'''
    body += prices_block('/estimate/')
    body += areas_strip('Plumbing services <em>near you</em>')
    body += gallery(['camera-tech', 'underground', 'jet-nozzle'])
    body += band('Not sure what <em>you need?</em>', 'Tell us what is happening and a licensed plumber will work out the rest.')
    body += '</main>\n' + footer()
    write(path, body); PAGES.append((path, '0.9'))

# ---------------------------------------------------------------- locations
def offices_block(skip=None):
    cells = ''
    for l in LOCATIONS:
        if l is skip: continue
        cells += f'<div class="office rv"><span class="label">{l["kind"]}</span><h3 style="margin-top:12px">{l["name"]}</h3><address>{esc(l["office"])}</address><a class="more" href="/{l["slug"]}/">Plumber in {l["name"]}</a></div>'
    return f'<div class="offices"{" style=grid-template-columns:1fr_1fr".replace("_"," ") if skip else ""}>{cells}</div>'

def build_location(l):
    path = f'/{l["slug"]}/'
    trail = [('Home', '/'), (f'Plumber {l["name"]}', path)]
    graph = [BUSINESS_REF, crumbs_schema(trail), faq_schema(l['faqs']),
             {"@type": "Plumber", "@id": DOMAIN + path + "#office", "name": f"Reliable Source Plumbing & Drains, {l['name']}", "url": DOMAIN + path,
              "telephone": "+1-289-233-7221", "priceRange": "$$", "image": DOMAIN + f"/img/{l['imgs'][0]}.webp", "parentOrganization": {"@id": DOMAIN + "/#business"},
              "address": {"@type": "PostalAddress", "streetAddress": l['street'], "addressLocality": l['locality'], "addressRegion": "ON", "postalCode": l['postal'], "addressCountry": "CA"},
              "openingHoursSpecification": BUSINESS["openingHoursSpecification"], "areaServed": {"@type": "City", "name": l['name']}}]
    maps = 'https://www.google.com/maps/search/?api=1&query=' + l['office'].replace(' ', '+').replace(',', '%2C')
    prose = ''.join(f'<p class="rv">{esc(p)}</p>' for p in l['body'])
    body = head(l['title'], l['meta'], path, graph, og_image=l['imgs'][0]) + header() + '<main id="main">\n'
    body += page_hero(trail, l['kind'], f'Plumber in <em>{l["name"]}</em>', esc(l['lede']), l['imgs'][0], facts=['24 hr service', 'Licensed &amp; WSIB compliant', '1-year warranty'])
    body += f'''<section aria-label="About our {l['name']} service">
  <div class="wrap split">
    <div class="prose"><span class="label rv">Local plumbers</span><h2 data-split style="margin-top:18px">Your plumber in <em>{l['name']}</em></h2>{prose}</div>
    <div>
      <div class="office rv" style="border:1px solid var(--line);margin-bottom:34px"><span class="label">{l['kind']}</span><h3 style="margin-top:12px">Reliable Source, {l['name']}</h3>
        <address>{esc(l['office'])}<br><a href="tel:{TEL}">{PHONE}</a><br>Open 24 hours, 7 days a week</address>
        <a class="more" href="{maps}" rel="noopener">Get directions</a></div>
      <h3 class="rv" style="margin-bottom:20px">Common calls in {l['name']}</h3>{ticks(l['problems'])}
    </div>
  </div>
</section>
<section style="padding-top:0" aria-label="Services in {l['name']}">
  <div class="wrap">
    <div class="head"><span class="label rv">Services</span><h2 data-split>Plumbing services in <em>{l['name']}</em></h2></div>
    {service_cards(SERVICES)}
  </div>
</section>
'''
    body += steps_block([('Call or request online', 'We answer at any hour.'), ('$100 diagnosis', 'A licensed plumber inspects the problem on site.'), ('Upfront quote', 'You approve the price before work starts.'), ('Done and tested', 'The work is completed, tested and covered by warranty.')], 'How it works', f'From your call to a <em>fixed</em> problem')
    body += gallery(l['imgs'])
    body += prices_block('/estimate/')
    body += faq_block(l['faqs'], f'Plumbing in {l["name"]}: <em>questions</em>')
    body += f'<section style="padding-top:0" aria-label="Other offices"><div class="wrap"><div class="head"><span class="label rv">Other offices</span><h2 data-split>Also <em>near you</em></h2></div>{offices_block(l)}</div></section>\n'
    body += band(f'Need a plumber in <em>{l["name"]}?</em>', 'We answer at any hour, and you approve the price before work starts.')
    body += '</main>\n' + footer()
    write(path, body); PAGES.append((path, '0.8'))

# ---------------------------------------------------------------- service-area pages
def area_links(exclude=None):
    items = [(l['name'], l['slug']) for l in LOCATIONS] + [(a['name'], a['slug']) for a in AREA_PAGES]
    order = {n: i for i, n in enumerate(AREAS)}
    items.sort(key=lambda x: order.get(x[0], 99))
    return ''.join(f'<li><a href="/{slug}/">{esc(name)}</a></li>' for name, slug in items if slug != exclude)

def areas_strip(heading='Plumbers <em>near you</em>', exclude=None):
    return f'''<section class="areas" style="padding-top:0" aria-label="Service areas"><div class="wrap">
  <div class="head"><span class="label rv">Service areas</span><h2 data-split>{heading}</h2></div>
  <ul class="area-list rv">{area_links(exclude)}</ul></div></section>
'''

def build_area(a):
    path = f'/{a["slug"]}/'; name = a['name']
    off = next(l for l in LOCATIONS if l['slug'] == a['office'])
    title = f'Plumber in {name} | 24 HR Drain & Plumbing | Reliable Source'
    if len(title) > 60: title = f'Plumber {name} | 24 HR Drain & Plumbing | Reliable Source'
    meta = f'Licensed plumbers in {name}: drain cleaning, camera inspections, hydro jetting, rough-ins and 24 hour emergencies. Upfront pricing. Call {PHONE}.'
    trail = [('Home', '/'), ('Service areas', '/service-areas/'), (f'Plumber {name}', path)]
    graph = [BUSINESS_REF, crumbs_schema(trail), faq_schema(a['faqs']),
             {"@type": "Service", "@id": DOMAIN + path + "#service", "name": f"Plumbing and drain services in {name}", "serviceType": "Plumbing", "url": DOMAIN + path,
              "provider": {"@id": DOMAIN + "/#business"}, "areaServed": {"@type": "City", "name": name, "containedInPlace": {"@type": "AdministrativeArea", "name": "Ontario"}},
              "hasOfferCatalog": {"@type": "OfferCatalog", "name": f"Plumbing services in {name}", "itemListElement": [{"@type": "Offer", "itemOffered": {"@type": "Service", "name": s['name'], "url": DOMAIN + f"/services/{s['slug']}/"}} for s in SERVICES]}}]
    prose = ''.join(f'<p class="rv">{esc(p)}</p>' for p in a['body'])
    all_names = {x['slug']: x['name'] for x in LOCATIONS + AREA_PAGES}
    near = ''.join(f'<li><a href="/{n}/">Plumber in {esc(all_names[n])}</a></li>' for n in a['near'])
    body = head(title, meta, path, graph, og_image=a['imgs'][0]) + header() + '<main id="main">\n'
    body += page_hero(trail, 'Service area', f'Plumber in <em>{name}</em>', esc(a['lede']), a['imgs'][0], facts=['24 hr service', 'Licensed &amp; WSIB compliant', '1-year warranty'])
    body += f'''<section aria-label="Plumbing in {name}">
  <div class="wrap split">
    <div class="prose"><span class="label rv">Local plumbers</span><h2 data-split style="margin-top:18px">Plumbing and drains in <em>{name}</em></h2>{prose}</div>
    <div>
      <div class="office rv" style="border:1px solid var(--line);margin-bottom:34px"><span class="label">Nearest office</span><h3 style="margin-top:12px">Reliable Source, {off['name']}</h3>
        <address>{esc(off['office'])}<br><a href="tel:{TEL}">{PHONE}</a><br>Open 24 hours, 7 days a week</address>
        <a class="more" href="/{off['slug']}/">About our {off['name']} office</a></div>
      <h3 class="rv" style="margin-bottom:20px">Common calls in {name}</h3>{ticks(a['problems'])}
      <h3 class="rv" style="margin:34px 0 14px">Nearby areas</h3><ul class="rv" style="list-style:none;padding:0;margin:0;display:grid;gap:8px">{near}</ul>
    </div>
  </div>
</section>
<section style="padding-top:0" aria-label="Services in {name}">
  <div class="wrap">
    <div class="head"><span class="label rv">Services</span><h2 data-split>Plumbing services in <em>{name}</em></h2></div>
    {service_cards(SERVICES)}
  </div>
</section>
'''
    body += steps_block([('Call or request online', 'We answer at any hour.'), ('$100 diagnosis', 'A licensed plumber inspects the problem on site.'), ('Upfront quote', 'You approve the price before work starts.'), ('Work and warranty', 'The job is done properly and covered by a 1-year warranty.')], 'How it works', f'From your call to a <em>fixed</em> problem')
    body += gallery(a['imgs'])
    body += prices_block('/estimate/')
    body += faq_block(a['faqs'], f'Plumbing in {name}: <em>questions</em>')
    body += band(f'Need a plumber in <em>{name}?</em>', 'We answer at any hour, and you approve the price before work starts.')
    body += '</main>\n' + footer()
    write(path, body); PAGES.append((path, '0.7'))

def build_areas_hub():
    path = '/service-areas/'; trail = [('Home', '/'), ('Service areas', path)]
    everything = [(l['name'], l['slug'], l['lede'], l['kind']) for l in LOCATIONS] + [(a['name'], a['slug'], a['lede'], 'Service area') for a in AREA_PAGES]
    order = {n: i for i, n in enumerate(AREAS)}; everything.sort(key=lambda x: order.get(x[0], 99))
    graph = [BUSINESS_REF, crumbs_schema(trail), {"@type": "ItemList", "name": "Reliable Source Plumbing service areas", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": f"Plumber in {n}", "url": DOMAIN + f"/{sl}/"} for i, (n, sl, _, _) in enumerate(everything)]}]
    cards = ''.join(f'<a class="areacard rv" href="/{sl}/"><span class="label">{esc(kind)}</span><h3>Plumber in {esc(n)}</h3><p>{esc(lede)}</p><span class="more">Plumbing in {esc(n)}</span></a>' for n, sl, lede, kind in everything)
    body = head('Plumbing Service Areas | Toronto & GTA | Reliable Source', f'Reliable Source Plumbing & Drains serves Toronto, York, Etobicoke, North York, Scarborough, Mississauga, Brampton, Vaughan, Markham and more. Call {PHONE}.', path, graph) + header() + '<main id="main">\n'
    body += page_hero(trail, 'Service areas', 'Plumbers across <em>Toronto and the GTA</em>', 'Three offices and licensed crews covering the city and the surrounding communities, 24 hours a day.', 'service-van', facts=['3 offices', '13 communities', '24 hr service'])
    body += f'<section aria-label="All service areas"><div class="wrap"><div class="head"><span class="label rv">Where we work</span><h2 data-split>Find your <em>local plumber</em></h2></div><div class="areagrid">{cards}</div></div></section>\n'
    body += band('Not sure if we cover <em>your street?</em>', 'Call us. We will tell you straight away.')
    body += '</main>\n' + footer()
    write(path, body); PAGES.append((path, '0.8'))

# ---------------------------------------------------------------- about / certs / contact
def build_about():
    path = '/about-us/'; trail = [('Home', '/'), ('About', path)]
    graph = [BUSINESS, crumbs_schema(trail), {"@type": "AboutPage", "url": DOMAIN + path, "name": "About Reliable Source Plumbing & Drains", "about": {"@id": DOMAIN + "/#business"}}]
    body = head('About Reliable Source Plumbing & Drains | Toronto', 'Founded in 2020, Reliable Source Plumbing & Drains serves Toronto homes, high-rises and businesses from offices in York, Etobicoke and Brampton.', path, graph, og_image='plumber-with-van') + header() + '<main id="main">\n'
    body += page_hero(trail, 'About us', 'The crew behind <em>the wolf</em>', 'Reliable Source Plumbing &amp; Drains has served Toronto and the GTA since 2020, with one rule: tell people the truth about their plumbing and the price before the work starts.', 'plumber-with-van')
    body += f'''<section aria-label="Our story">
  <div class="wrap split">
    <div class="prose"><span class="label rv">Our story</span><h2 data-split style="margin-top:18px">Founded in <em>2020</em></h2>
      <p class="rv">Reliable Source Plumbing &amp; Drains Ltd. was founded in 2020 and has grown into a team with more than 20 years of combined field experience across the crew.</p>
      <p class="rv">We have completed projects for homes, apartment buildings, hotels, schools, healthcare facilities and commercial properties. The same licensed plumbers who look after the plumbing behind the scenes at Casa Loma answer calls for a blocked kitchen sink.</p>
      <p class="rv">The phone is answered 24 hours a day, every day of the year. We ask a few questions and often request photos, so the plumber arrives knowing what to expect and carrying the right parts.</p></div>
    <figure class="photo tall rv">{img('van-casa-loma')}</figure>
  </div>
</section>
<section class="dark" aria-label="By the numbers">
  <div class="wrap">
    <div class="prices four">
      <div class="price rv" style="--d:0"><b>2020</b><strong>Founded</strong><span>Serving Toronto and the GTA.</span></div>
      <div class="price rv" style="--d:1"><b>20+</b><strong>Years combined</strong><span>Field experience across the crew.</span></div>
      <div class="price rv" style="--d:2"><b>3</b><strong>Offices</strong><span>York, Etobicoke and Brampton.</span></div>
      <div class="price rv" style="--d:3"><b>24 HR</b><strong>Service</strong><span>365 days a year.</span></div>
    </div>
  </div>
</section>
<section aria-label="What we stand for">
  <div class="wrap">
    <div class="head"><span class="label rv">How we work</span><h2 data-split>Three things we <em>will not</em> bend on</h2></div>
    <div class="cards">
      <div class="card rv"><span class="n">01</span><h3>Honest recommendations</h3><p>You see the problem, often on camera, before we suggest a repair. If a simple fix will do, that is what you are quoted.</p></div>
      <div class="card rv"><span class="n">02</span><h3>Clear, upfront pricing</h3><p>A $100 diagnosis fee, a $250 after-hours fee quoted before we head out, and a repair price you approve first. No hidden charges.</p></div>
      <div class="card rv"><span class="n">03</span><h3>Dependable service</h3><p>Licensed, insured and WSIB compliant, with a 1-year warranty on repairs unless your quote or invoice says otherwise.</p></div>
    </div>
  </div>
</section>
'''
    body += gallery(['rough-crew', 'camera-tech', 'service-van'], 'The team', 'On the job <em>across the GTA</em>')
    body += f'<section aria-label="Offices"><div class="wrap"><div class="head"><span class="label rv">Offices</span><h2 data-split>Three offices, <em>one crew</em></h2></div>{offices_block()}<p class="rv" style="margin-top:40px"><a class="btn btn-dark" href="/certifications/">See our licences and certifications</a></p></div></section>\n'
    body += band('Put us <em>to work</em>', 'Call us or build an estimate online in under a minute.')
    body += '</main>\n' + footer()
    write(path, body); PAGES.append((path, '0.6'))

def build_certs():
    path = '/certifications/'; trail = [('Home', '/'), ('Certifications', path)]
    graph = [BUSINESS, crumbs_schema(trail)]
    creds = [
        ('City of Toronto plumbing contractor', 'Licence T94-5410854', 'Our City of Toronto plumbing contractor licence is current and can be checked through the City\'s business licence lookup. A T94 licence covers the full range of plumbing and drain work, including work eligible for the City\'s basement flooding subsidy.'),
        ('WSIB compliant', 'Workplace Safety and Insurance Board', 'Workplace injury coverage is in place for every job. That protects our plumbers and it protects you as the property owner.'),
        ('Skilled Trades Ontario', 'Ontario trade qualification', 'Our plumbers meet Ontario\'s trade qualification standards and work under Skilled Trades Ontario requirements.'),
        ('Master plumber', 'Licensed master plumber', 'A licensed master plumber is on the team and stands behind the work.'),
        ('Red Seal journeyman', 'Interprovincial certification', 'Red Seal certification is the national standard of excellence for the skilled trades in Canada.'),
        ('Licensed and insured', 'Residential, commercial and high-rise', 'We are licensed and insured for residential, commercial and high-rise work.'),
    ]
    rows = ''.join(f'<div class="row rv" style="grid-template-columns:90px 1fr 1.3fr"><span class="n">{i+1:02d}</span><div><h3>{esc(t)}</h3><p style="color:var(--teal);font-weight:500;margin-top:8px">{esc(sub)}</p></div><p>{esc(d)}</p></div>' for i, (t, sub, d) in enumerate(creds))
    body = head('Licences & Certifications | Reliable Source Plumbing', 'Reliable Source Plumbing & Drains: City of Toronto plumbing contractor licence T94-5410854, WSIB compliant, Skilled Trades Ontario, licensed and insured.', path, graph) + header() + '<main id="main">\n'
    body += page_hero(trail, 'Licences &amp; certifications', 'Qualified for the job, <em>on paper too</em>', 'Ask to see any of these before we start. A licensed contractor protects your home, your insurance and your eligibility for City subsidies.', None,
                      facts=['Licence T94-5410854', 'WSIB compliant', 'Licensed &amp; insured'])
    body += f'<section aria-label="Credentials"><div class="wrap"><div class="rows">{rows}</div></div></section>\n'
    body += f'''<section style="background:var(--cream-2)" aria-label="Certificates">
  <div class="wrap"><div class="logos rv">{img('wsib', '(max-width:1000px) 80vw, 420px')}{img('skilled-trades-ontario', '(max-width:1000px) 80vw, 420px')}</div></div>
</section>
<section aria-label="Why it matters">
  <div class="wrap split">
    <div class="prose"><span class="label rv">Why it matters</span><h2 data-split style="margin-top:18px">What a licence <em>protects</em></h2>
      <p class="rv">Plumbing work in Toronto has to meet the Ontario Building Code, and some work, such as a backwater valve, needs a permit and an inspection. A licensed contractor knows which rules apply and builds to them.</p>
      <p class="rv">Licensing also matters for money. The City of Toronto only pays its basement flooding subsidy when the work was done by a contractor holding a valid City business licence at the time.</p>
      <p class="rv">Every repair we complete carries a 1-year warranty unless your quote or invoice states otherwise.</p></div>
    <div><h3 class="rv" style="margin-bottom:20px">Before hiring any plumber</h3>{ticks(['Ask for the licence number and look it up','Confirm WSIB coverage','Get the price in writing before work starts','Ask what warranty comes with the repair','Check that permits are handled where required'])}</div>
  </div>
</section>
'''
    body += band('Licensed plumbers, <em>24 hours</em>', 'Call us or build an estimate online.')
    body += '</main>\n' + footer()
    write(path, body); PAGES.append((path, '0.6'))

def contact_form(kind='contact', ok='Thank you. We will be in touch shortly.', extra=''):
    return f'''<form class="form" data-api="/api/request.php" data-ok="{ok}"{extra} novalidate>
  <input type="hidden" name="type" value="{kind}">
  <div class="r2"><div><label for="f-name">Name</label><input id="f-name" name="name" autocomplete="name" required></div>
  <div><label for="f-phone">Phone</label><input id="f-phone" name="phone" type="tel" autocomplete="tel" inputmode="tel"></div></div>
  <div class="r2"><div><label for="f-email">Email</label><input id="f-email" name="email" type="email" autocomplete="email"></div>
  <div><label for="f-postal">Postal code</label><input id="f-postal" name="postal" autocomplete="postal-code"></div></div>
  <div><label for="f-msg">How can we help?</label><textarea id="f-msg" name="message"></textarea></div>
  <div class="hp" aria-hidden="true"><label>Website<input name="website" tabindex="-1" autocomplete="off"></label></div>
  <p class="note">For anything urgent, please call <a href="tel:{TEL}">{PHONE}</a>. We answer 24 hours.</p>
  <div class="msg" role="status"></div>
  <div><button class="btn btn-dark" type="submit">Send</button></div>
</form>'''

def build_contact():
    path = '/contact/'; trail = [('Home', '/'), ('Contact', path)]
    graph = [BUSINESS, crumbs_schema(trail), {"@type": "ContactPage", "url": DOMAIN + path, "name": "Contact Reliable Source Plumbing & Drains"}]
    body = head('Contact Reliable Source Plumbing | Toronto, 24 Hours', 'Contact Reliable Source Plumbing & Drains. Call 289-233-7221 at any hour, send a message, or visit 554 Caledonia Rd, York. Offices in Etobicoke and Brampton.', path, graph) + header() + '<main id="main">\n'
    body += page_hero(trail, 'Contact', 'Talk to <em>our team</em>', 'Open 24 hours a day, 7 days a week, 365 days a year, including weekends and holidays.', None,
                      cta=f'<a class="btn btn-gold" href="tel:{TEL}">Call {PHONE}</a><a class="btn btn-line" href="mailto:{EMAIL}">Email us</a>')
    body += f'''<section aria-label="Contact details">
  <div class="wrap split">
    <div><span class="label rv">Send a message</span><h2 data-split style="margin:18px 0 30px">Not urgent? <em>Write to us</em></h2>{contact_form()}</div>
    <div>
      <div class="office rv" style="border:1px solid var(--line)"><span class="label">Head office</span><h3 style="margin-top:12px">Reliable Source Plumbing &amp; Drains Ltd.</h3>
      <address>554 Caledonia Rd<br>York, ON M6E 4V4</address>
      <p><a href="tel:{TEL}" style="font-family:var(--serif);font-size:2.6rem;text-decoration:none;color:var(--teal)">{PHONE}</a></p>
      <p style="margin:8px 0 18px"><a href="mailto:{EMAIL}">{EMAIL}</a></p>
      <a class="more" href="https://www.google.com/maps/search/?api=1&query=554+Caledonia+Rd%2C+York%2C+ON+M6E+4V4" rel="noopener">Get directions</a></div>
      {ticks(['Phones answered 24 hours','Free, no-obligation quotes','$100 diagnosis fee','1-year warranty on repairs'])}
      <p class="rv" style="margin-top:26px"><a href="https://www.facebook.com/reliablesourceplumbing" rel="noopener">Facebook</a> · <a href="https://www.instagram.com/reliablesourceplumbing" rel="noopener">Instagram</a></p>
    </div>
  </div>
</section>
<section style="padding-top:0" aria-label="Offices"><div class="wrap"><div class="head"><span class="label rv">Offices</span><h2 data-split>Where to <em>find us</em></h2></div>{offices_block()}</div></section>
<section style="padding:0" aria-label="Map"><iframe class="map" title="Map showing 554 Caledonia Rd, York" loading="lazy" referrerpolicy="no-referrer-when-downgrade" src="https://www.google.com/maps?q=554+Caledonia+Rd,+York,+ON+M6E+4V4&z=12&output=embed"></iframe></section>
'''
    body += '''<section aria-label="What happens when you contact us"><div class="wrap split">
  <div class="prose"><span class="label rv">What to expect</span><h2 data-split style="margin-top:18px">What happens <em>when you call</em></h2>
    <p class="rv">A person answers, at any hour. Tell us what is happening: a clogged drain, a leak, a backed-up basement, or a project you are planning. If it is an emergency, say so first.</p>
    <p class="rv">A licensed plumber comes to diagnose the problem for a $100 fee. You get a clear explanation and an upfront price, and nothing is started until you approve it. After-hours visits carry a $250 fee that we quote before we head out.</p>
    <p class="rv">For quotes on rough-ins, custom homes and commercial work, send the drawings or a short description through the form and we will reply with next steps.</p></div>
  <div><h3 class="rv" style="margin-bottom:20px">Have this ready if you can</h3>''' + ticks(['Your address and a phone number', 'What is happening and when it started', 'Whether water is still running or backing up', 'Photos, if it is safe to take them']) + '''</div>
</div></section>
'''
    body += areas_strip('Plumbers across <em>Toronto and the GTA</em>')
    body += '</main>\n' + footer()
    write(path, body); PAGES.append((path, '0.7'))

# ---------------------------------------------------------------- estimator
def build_estimate():
    path = '/estimate/'; trail = [('Home', '/'), ('Estimate', path)]
    graph = [BUSINESS_REF, crumbs_schema(trail), {"@type": "WebPage", "url": DOMAIN + path, "name": "Plumbing price estimator"}]
    body = head('Plumbing Cost Estimator Toronto | Reliable Source', 'Get a plumbing price range in under a minute. Choose a service, answer a few questions and see an estimate for drains, hydro-jetting, rough-ins and more.', path, graph, noindex=True) + header() + '<main id="main">\n'
    body += page_hero(trail, 'Price estimator', 'Build your <em>estimate</em>', 'Pick a service, answer a few questions and see a price range straight away. Then send it to us or call to book.', None,
                      cta=f'<a class="btn btn-gold" href="#estimator">Start the estimate</a><a class="btn btn-line" href="tel:{TEL}">Call {PHONE}</a>')
    form = contact_form('estimate', 'Thank you. We have your estimate and will call you to confirm.', ' data-extra="RS_ESTIMATE"').replace('<div><button class="btn btn-dark" type="submit">Send</button></div>',
        '<div class="est-nav"><button class="btn" type="button" data-go="2">Back</button><button class="btn btn-dark" type="submit">Send request</button></div>').replace('How can we help?', 'Anything we should know?')
    body += f'''<section aria-label="Estimator">
  <div class="wrap">
    <div class="est" id="estimator">
      <div>
        <ol class="est-steps"><li class="on">1. Service</li><li>2. Details</li><li>3. Timing</li><li>4. Send</li></ol>
        <div class="est-panel on">
          <h2>What do you need help with?</h2><p>Choose the closest match. You can change it later.</p>
          <div class="opts" id="est-services"><p>Loading services…</p></div>
          <div class="est-nav"><span></span><button class="btn btn-dark" type="button" id="next-0" data-go="1" disabled>Next</button></div>
        </div>
        <div class="est-panel">
          <h2 id="est-q">Details</h2><p>This sets the price range.</p>
          <div id="est-details"></div>
          <div class="est-nav"><button class="btn" type="button" data-go="0">Back</button><button class="btn btn-dark" type="button" id="next-1" data-go="2" disabled>Next</button></div>
        </div>
        <div class="est-panel">
          <h2>When and where?</h2><p>After-hours calls carry a $250 fee that is always quoted before we head out.</p>
          <div class="est-sub" style="margin-top:0">When do you need us?</div>
          <div class="opts">
            <label class="opt"><input type="radio" name="timing" value="standard" checked><span>Regular hours<small>Weekdays, daytime</small></span></label>
            <label class="opt"><input type="radio" name="timing" value="after"><span>After hours<small>Nights, weekends or holidays</small></span></label>
          </div>
          <div class="est-sub">Type of property</div>
          <div class="opts">
            <label class="opt"><input type="radio" name="property" value="house" checked><span>House or townhouse</span></label>
            <label class="opt"><input type="radio" name="property" value="condo"><span>Condo or apartment</span></label>
            <label class="opt"><input type="radio" name="property" value="commercial"><span>Commercial</span></label>
            <label class="opt"><input type="radio" name="property" value="highrise"><span>High-rise or multi-residential</span></label>
          </div>
          <div class="est-sub">Discount</div>
          <div class="opts one"><label class="opt check"><input type="checkbox" id="first-time"><span>This is my first time using Reliable Source<small>First-time customers get 10% off labour</small></span></label></div>
          <div class="est-nav"><button class="btn" type="button" data-go="1">Back</button><button class="btn btn-dark" type="button" data-go="3">Next</button></div>
        </div>
        <div class="est-panel">
          <h2>Send your request</h2><p>We will call to confirm the details and book a time. Nothing is charged online.</p>
          {form}
        </div>
      </div>
      <aside class="summary" aria-live="polite">
        <span class="label">Your estimate</span>
        <h3 id="sum-title" style="margin-top:12px;font-size:1.9rem">Your estimate</h3>
        <div class="range" id="sum-range">—<small>Choose a service and a few details to see a price range.</small></div>
        <ul id="sum-lines"></ul>
        <p class="fine">This is a guide only. Every job is confirmed on site by a licensed plumber, and you approve the final price before any work begins.</p>
        <a class="btn btn-gold" href="tel:{TEL}">Call {PHONE}</a>
      </aside>
    </div>
  </div>
</section>
'''
    body += steps_block([('Estimate online', 'See a price range in under a minute.'), ('We confirm', 'We call to check the details and book a time.'), ('On-site price', 'A licensed plumber confirms the price before starting.'), ('Work and warranty', 'The job is completed, tested and covered for a year.')], 'What happens next', 'From estimate to <em>finished job</em>')
    body += faq_block([
        ('How accurate is the online estimate?', 'It is a guide based on typical jobs. The plumber confirms the price on site once they have seen the problem, and you approve it before any work starts.'),
        ('What is the diagnosis fee?', 'A licensed plumber inspects the problem on site for $100 and gives you an upfront price for the repair.'),
        ('When does the after-hours fee apply?', 'Nights, weekends and holidays. The $250 fee is quoted on the phone before we head out.'),
        ('Is there a discount for new customers?', 'Yes. First-time customers get 10% off labour.'),
        ('Do I have to pay anything online?', 'No. The estimator only sends your details to our office. Nothing is charged online.')], 'About the <em>estimate</em>')
    body += '</main>\n' + footer(f'<script src="/assets/estimate.js?v={V}" defer></script>\n')
    write(path, body)  # not in the sitemap while it is noindex

# ---------------------------------------------------------------- blog
import datetime
def nice_date(d):
    return datetime.date.fromisoformat(d).strftime('%B %-d, %Y')

def post_card(p, feature=False, tag='h2'):
    return f'''<a class="post-card{' feature' if feature else ''} rv" href="/{p['slug']}/" data-cat="{esc(p['cat'])}">
  <figure class="photo">{img(p['img'], '(max-width:1000px) 100vw, 50vw' if feature else '(max-width:620px) 100vw, 33vw')}</figure>
  <div><div class="meta">{esc(p['cat'])} · {nice_date(p['date'])} · {p['read']} min read</div><{tag}>{esc(p['title'])}</{tag}><p>{esc(p['excerpt'])}</p></div>
</a>'''

def build_blog():
    path = '/blogs/'; trail = [('Home', '/'), ('Blog', path)]
    graph = [BUSINESS_REF, crumbs_schema(trail), {"@type": "Blog", "url": DOMAIN + path, "name": "Reliable Source Plumbing blog", "publisher": {"@id": DOMAIN + "/#business"},
             "blogPost": [{"@type": "BlogPosting", "headline": p['title'], "url": f"{DOMAIN}/{p['slug']}/", "datePublished": p['date']} for p in POSTS]}]
    cats = []
    for p in POSTS:
        if p['cat'] not in cats: cats.append(p['cat'])
    fl = '<button class="on" data-cat="all" type="button">All</button>' + ''.join(f'<button data-cat="{esc(c)}" type="button">{esc(c)}</button>' for c in cats)
    cards = post_card(POSTS[0], True) + ''.join(post_card(p) for p in POSTS[1:])
    body = head('Plumbing Blog: Advice for Toronto Homeowners', 'Plain-language plumbing advice from licensed Toronto plumbers: drains, flood protection, renovations, subsidies and what things cost.', path, graph) + header() + '<main id="main">\n'
    body += page_hero(trail, 'Blog', 'Plumbing advice, <em>plainly put</em>', 'Written by the plumbers who do the work. Read, ask a question in the comments, and we will answer.', None,
                      cta=f'<a class="btn btn-gold" href="#posts">Read the latest</a><a class="btn btn-line" href="/estimate/">Get an estimate</a>')
    body += f'''<section aria-label="Articles">
  <div class="wrap">
    <div class="filters">{fl}<input class="search" id="post-search" type="search" placeholder="Search articles" aria-label="Search articles"></div>
    <div class="post-grid" id="posts">{cards}</div>
    <p id="no-posts" hidden style="color:var(--muted);padding:30px 0">No articles match that search.</p>
  </div>
</section>
'''
    body += band('Have a plumbing <em>question?</em>', 'Ask in the comments on any article, or call us at any hour.')
    body += '</main>\n' + footer(f'<script src="/assets/blog.js?v={V}" defer></script>\n')
    write(path, body); PAGES.append((path, '0.7'))

def build_post(p):
    path = f'/{p["slug"]}/'; trail = [('Home', '/'), ('Blog', '/blogs/'), (p['title'], path)]
    words = len(re.sub(r'<[^>]+>', ' ', p['body']).split())
    graph = [BUSINESS_REF, crumbs_schema(trail), {"@type": "BlogPosting", "headline": p['title'], "description": p['meta'], "url": DOMAIN + path, "mainEntityOfPage": DOMAIN + path,
             "datePublished": p['date'], "dateModified": p['date'], "wordCount": words, "articleSection": p['cat'], "image": f"{DOMAIN}/img/{p['img']}.webp",
             "author": {"@type": "Person", "name": "Danny Mc"}, "publisher": {"@id": DOMAIN + "/#business"}, "inLanguage": "en-CA"}]
    toc = ''.join(f'<li><a href="#{i}">{html.unescape(t)}</a></li>' for i, t in re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', p['body']))
    related = ''.join(post_card(x, tag='h3') for x in POSTS if x is not p)
    body = head(p['seo_title'], p['meta'], path, graph, og_image=p['img'], og_type='article', extra=f'<meta property="article:published_time" content="{p["date"]}">\n') + header() + '<main id="main">\n'
    body += f'''<section class="page-hero wrapfx plain" style="padding-bottom:70px">
  <div class="wrap">
    <div style="max-width:980px">
      {crumbs(trail[:2] + [(p['cat'], path)])}
      <h1 data-split data-load style="font-size:clamp(2.6rem,5.6vw,4.8rem)">{esc(p['title'])}</h1>
      <p class="post-meta" style="color:var(--gold);margin-top:24px">By Danny Mc · <time datetime="{p['date']}">{nice_date(p['date'])}</time> · {p['read']} min read</p>
    </div>
  </div>
</section>
<section style="padding:0;background:var(--ink)"><div class="wrap"><figure class="photo wide" style="max-width:1100px;margin:0 auto;transform:translateY(40px)">{img(p['img'], '(max-width:1100px) 100vw, 1100px', eager=True)}</figure></div></section>
<article style="padding:110px 0 80px">
  <div class="wrap article">
    <nav class="toc" aria-label="In this article"><b>In this article</b><ol>{toc}</ol></nav>
    <div class="body">{p['body']}
      <div class="inline-cta"><b>Need a hand with this?</b><span style="display:flex;gap:10px;flex-wrap:wrap"><a class="btn btn-gold" href="tel:{TEL}">Call {PHONE}</a><a class="btn btn-line" href="/estimate/">Get an estimate</a></span></div>
    </div>
  </div>
</article>
<section style="background:var(--cream-2)" aria-label="Comments">
  <div class="wrap">
    <div class="comments" id="comments" data-post="{p['slug']}">
      <span class="label">Join in</span>
      <h2 id="c-count" style="font-size:clamp(2.2rem,4.4vw,3.4rem);margin:16px 0 10px">Comments</h2>
      <div id="c-list"><p class="c-empty">Loading comments…</p></div>
      <h3 style="margin:44px 0 20px">Leave a comment</h3>
      <form class="form" id="c-form" novalidate>
        <div class="r2"><div><label for="c-name">Name</label><input id="c-name" name="name" maxlength="60" autocomplete="name" required></div>
        <div><label for="c-email">Email (not published)</label><input id="c-email" name="email" type="email" maxlength="120" autocomplete="email"></div></div>
        <div><label for="c-text">Comment or question</label><textarea id="c-text" name="text" maxlength="1500" required></textarea></div>
        <div class="hp" aria-hidden="true"><label>Website<input name="website" tabindex="-1" autocomplete="off"></label></div>
        <p class="note">Be kind and stay on topic. Links are not allowed. Your email is never shown.</p>
        <div class="msg" role="status"></div>
        <div><button class="btn btn-dark" type="submit">Post comment</button></div>
      </form>
    </div>
  </div>
</section>
<section aria-label="More articles"><div class="wrap"><div class="head"><span class="label rv">Keep reading</span><h2 data-split>More from <em>the blog</em></h2></div><div class="post-grid" style="grid-template-columns:1fr 1fr">{related}</div></div></section>
'''
    body += '</main>\n' + footer(f'<script src="/assets/blog.js?v={V}" defer></script>\n')
    write(path, body); PAGES.append((path, '0.6'))

# ---------------------------------------------------------------- home
def build_home():
    m = open(HERE + '/home_main.html', encoding='utf-8').read()
    m = m.replace('%%AREA_LINKS%%', area_links())
    def sub(a, b, count=1):
        nonlocal m
        assert a in m, a[:70]
        m = m.replace(a, b, count)
    sub('<svg viewBox="0 0 661.59 706.13" aria-hidden="true"><use href="#rs-logo"/></svg>\n    </div>', '<img class="static-logo" src="/logo.svg" width="340" height="363" alt="">\n    </div>')
    sub('<svg class="rv" viewBox="0 0 661.59 706.13" aria-hidden="true"><use href="#rs-logo"/></svg>', '<img class="rv" src="/logo.svg" width="150" height="160" alt="" loading="lazy">')
    slides = ''
    for i, (k, cap) in enumerate(SLIDES):
        slides += f'<figure class="slide">{img(k, "(max-width:1000px) 100vw, 45vw", defer=i > 1)}<figcaption>{esc(cap)}</figcaption></figure>'
    slider = f'''<div class="slider rv" data-auto="4200" role="region" aria-roledescription="carousel" aria-label="Photos of recent work">
      {slides}
      <span class="count" aria-hidden="true"></span><div class="bar" aria-hidden="true"><i></i></div>
      <div class="nav"><button class="prev" type="button" aria-label="Previous photo">←</button><button class="next" type="button" aria-label="Next photo">→</button></div>
    </div>'''
    m = re.sub(r'<figure class="rv">\s*<img src="https://reliablesourceplumbing\.ca/wp-content/uploads/2026/09/casa-loma\.jpeg".*?</figure>', lambda _: slider, m, flags=re.S)
    assert 'class="slider' in m
    for a, b in [('href="/contact"', 'href="/contact/"'), ('href="/services"', 'href="/services/"'), ('href="/blogs"', 'href="/blogs/"')]:
        m = m.replace(a, b)
    m = m.replace('<a class="btn btn-line" href="/contact/">Free estimate</a>', '<a class="btn btn-line" href="/estimate/">Free estimate</a>')
    sub('<a href="/contact/">request a free estimate</a>', '<a href="/estimate/">build a free estimate</a>')
    # estimator button under the price grid
    sub('''<div class="price rv" style="--d:4"><b>1 yr</b><strong>Warranty</strong><span>On all repairs we complete.</span></div>
    </div>''', '''<div class="price rv" style="--d:4"><b>1 yr</b><strong>Warranty</strong><span>On all repairs we complete.</span></div>
    </div>
    <p class="rv" style="margin-top:40px"><a class="btn btn-gold" href="/estimate/">Build your estimate</a></p>''')
    refs = '''<section aria-label="References">
  <div class="wrap">
    <div class="head"><span class="label rv">References</span><h2 data-split>Trusted by <em>Toronto properties</em></h2><p class="rv">From a national historic landmark to schools, hotels and apartment buildings, the same licensed crew looks after them all.</p></div>
    <div class="refs">
      <div class="ref named rv"><b>Casa Loma</b><span>Ongoing plumbing maintenance</span></div>
      <div class="ref named logo rv"><img src="/img/ref-satin-graphic.svg" alt="Satin Graphic logo" width="582" height="93" loading="lazy" decoding="async"><span>Client</span></div>
      <div class="ref named rv"><b>Leal Group</b><span>Client</span></div>
      <div class="ref rv"><b>Hotels</b><span>Sector</span></div>
      <div class="ref rv"><b>Schools</b><span>Sector</span></div>
      <div class="ref rv"><b>Healthcare facilities</b><span>Sector</span></div>
      <div class="ref rv"><b>Apartment buildings</b><span>Sector</span></div>
      <div class="ref rv"><b>Commercial properties</b><span>Sector</span></div>
    </div>
  </div>
</section>

'''
    sub('<section aria-labelledby="rev-h">', refs + '<section aria-labelledby="rev-h">')
    m = re.sub(r'<!-- TODO: replace each summary.*?</div>\s*</div>\s*</section>', lambda _: '''<div class="cards">
      <div class="card rv"><span class="n">01</span><h3>Fast to book</h3><p>Customers mention getting an appointment quickly, including evenings and weekends.</p></div>
      <div class="card rv"><span class="n">02</span><h3>Clearly explained</h3><p>They mention technicians walking them through the problem and the fix before starting.</p></div>
      <div class="card rv"><span class="n">03</span><h3>Left clean</h3><p>They mention tidy work areas and practical advice on preventing the next problem.</p></div>
    </div>
    <p class="rv" style="margin-top:40px"><a class="btn btn-dark" href="https://www.google.com/maps/search/?api=1&amp;query=Reliable+Source+Plumbing+%26+Drains+554+Caledonia+Rd+York+ON" rel="noopener">Read our reviews on Google</a></p>
  </div>
</section>''', m, flags=re.S)
    assert 'Read our reviews on Google' in m and 'Alyssa' not in m
    blog = '<section aria-label="From the blog"><div class="wrap"><div class="head"><span class="label rv">From the blog</span><h2 data-split>Plumbing advice for <em>Toronto homeowners</em></h2></div><div class="post-grid">' + ''.join(post_card(p, tag='h3') for p in POSTS) + '</div><p class="rv" style="margin-top:44px"><a class="btn btn-dark" href="/blogs/">All articles</a></p></div></section>\n\n'
    sub('<section class="final wrapfx"', blog + '<section class="final wrapfx"')
    home_faqs = [(q, a) for q, a in re.findall(r'<details(?: open)?><summary>(.*?)</summary><p>(.*?)</p></details>', m)]
    graph = [BUSINESS, {"@type": "WebSite", "@id": DOMAIN + "/#website", "url": DOMAIN + "/", "name": "Reliable Source Plumbing & Drains", "inLanguage": "en-CA", "publisher": {"@id": DOMAIN + "/#business"}},
             faq_schema([(html.unescape(q), html.unescape(a)) for q, a in home_faqs])]
    frames = len(glob.glob('/home/claude/frames/f-*.webp'))
    body = head('Plumber Toronto | 24 HR Emergency Plumbing | Reliable Source', 'Licensed Toronto plumbers answering 24 hours. Drain snaking, camera and locating, hydro-jetting, rough-ins, custom homes and backflow testing. Call 289-233-7221.', '/', graph,
) + header() + '<main id="main">\n' + m + '</main>\n' + footer(f'<script src="/assets/hero.js?v={V}" defer></script>\n')
    write('/', body); PAGES.insert(0, ('/', '1.0'))
    return frames

def build_account():
    path = '/account/'
    body = head('My account | Reliable Source Plumbing', 'Sign in to see your Reliable Source Plumbing quotes, invoices and customer promotions.', path, [BUSINESS_REF], noindex=True) + header() + '<main id="main">\n'
    body += page_hero([('Home', '/'), ('My account', path)], 'Customer account', 'Your quotes, invoices <em>and offers</em>', 'Sign in or create a free account to see the quotes and invoices we have sent you, and the current promotions for customers.', None)
    body += '<section><div class="wrap"><div id="account" aria-live="polite"><p>Loading…</p></div><noscript><p>The customer account needs JavaScript. You can also call us at {PHONE}.</p></noscript></div></section>\n</main>\n'
    body += footer(f'<script src="/assets/account.js?v={V}" defer></script>')
    write(path, body.replace('{PHONE}', PHONE))

def build_404():
    body = head('Page not found | Reliable Source Plumbing', 'That page could not be found. Call 289-233-7221 or browse our plumbing services.', '/404.html', [BUSINESS_REF], noindex=True) + header() + '<main id="main">\n'
    body += page_hero([('Home', '/'), ('Not found', '/404.html')], 'Error 404', 'That page has <em>gone down the drain</em>', 'The link may be old or mistyped. Try one of these instead, or call us at any hour.', None,
                      cta=f'<a class="btn btn-gold" href="/">Home</a><a class="btn btn-line" href="/services/">Services</a><a class="btn btn-line" href="/estimate/">Estimate</a><a class="btn btn-line" href="tel:{TEL}">Call {PHONE}</a>')
    body += '</main>\n' + footer()
    write('/404.html', body)

import hashlib, base64
ANIM_JS = "if(!window.matchMedia('(prefers-reduced-motion: reduce)').matches&&!(window.top!==window&&/[?&]edit=/.test(location.search))){document.documentElement.className='anim';}try{if(localStorage.getItem('rs-theme')==='light')document.documentElement.classList.add('light');}catch(e){}"
ANIM_HASH = base64.b64encode(hashlib.sha256(ANIM_JS.encode()).digest()).decode()
CSP = ("default-src 'self'; script-src 'self' 'sha256-" + ANIM_HASH + "'; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
       "font-src 'self' https://fonts.gstatic.com; img-src 'self' data:; connect-src 'self'; frame-src 'self' https://www.google.com; "
       "object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'self'; upgrade-insecure-requests")
HTACCESS = '''# Reliable Source Plumbing
Options -Indexes
DirectoryIndex index.html
ErrorDocument 404 /404.html
ErrorDocument 403 /404.html
AddDefaultCharset UTF-8
ServerSignature Off

<IfModule mod_rewrite.c>
RewriteEngine On
@@HOST@@# always HTTPS
RewriteCond %{HTTPS} !=on
RewriteRule ^ https://%{HTTP_HOST}%{REQUEST_URI} [R=301,L]
# one address per page: /index.html and /page/index.html go to the folder address
RewriteCond %{THE_REQUEST} \\s/+(.*/)?index\\.html[\\s?]
RewriteRule ^(.*/)?index\\.html$ /$1 [R=301,L]
# old URLs from the previous site
RewriteRule ^services/new-plumbing-installations/?$ /services/plumbing-rough-ins/ [R=301,L]
RewriteRule ^contact-us/?$ /contact/ [R=301,L]
RewriteRule ^blog/?$ /blogs/ [R=301,L]
@@OLD@@
# private folders, hidden files, and no scripts outside /api
RewriteRule ^data(/|$) - [F,L]
RewriteRule ^api/((config|lib|admin_setup|editor)\\.php|.*\\.json)$ - [F,L]
RewriteRule (^|/)\\.(?!well-known/) - [F,L]
RewriteRule ^(img|hero|hero-hd|assets|data|admin)/.*\\.(php\\d?|phtml|phar|pl|py|cgi|sh)$ - [F,L]
# only the two public endpoints accept POST
RewriteCond %{REQUEST_METHOD} !^(GET|HEAD|POST)$
RewriteRule ^ - [F,L]
RewriteCond %{REQUEST_METHOD} =POST
RewriteCond %{REQUEST_URI} !^/api/(comments|request|admin|hit|account)\\.php$
RewriteRule ^ - [F,L]
</IfModule>

# never serve archives, backups, logs or source files
<FilesMatch "\\.(zip|tar|gz|sql|bak|old|log|ini|md|jsonl|py|sh|env|lock)$">
Require all denied
</FilesMatch>

<IfModule mod_headers.c>
Header always set Strict-Transport-Security "max-age=31536000"
Header always set X-Content-Type-Options "nosniff"
Header always set X-Frame-Options "SAMEORIGIN"
Header always set Referrer-Policy "strict-origin-when-cross-origin"
Header always set Permissions-Policy "camera=(), microphone=(), geolocation=(), payment=(), usb=()"
Header always set Cross-Origin-Opener-Policy "same-origin"
Header always set Content-Security-Policy "__CSP__"
Header always unset X-Powered-By
</IfModule>

<IfModule mod_deflate.c>
AddOutputFilterByType DEFLATE text/html text/css application/javascript application/json image/svg+xml text/plain application/xml
</IfModule>

<IfModule mod_expires.c>
ExpiresActive On
ExpiresByType image/webp "access plus 1 year"
ExpiresByType image/svg+xml "access plus 1 month"
ExpiresByType text/css "access plus 1 month"
ExpiresByType application/javascript "access plus 1 month"
ExpiresByType application/json "access plus 1 hour"
ExpiresByType text/html "access plus 10 minutes"
</IfModule>
'''.replace('__CSP__', CSP)

def main():
    keep = '--keep-data' in sys.argv and os.path.isdir(OUT + '/data')  # tests only: keep panel data and uploads across a rebuild
    if keep:
        shutil.rmtree('/tmp/rs-keep', ignore_errors=True); os.makedirs('/tmp/rs-keep'); shutil.move(OUT + '/data', '/tmp/rs-keep/data')
        if os.path.isdir(OUT + '/img/u'): shutil.move(OUT + '/img/u', '/tmp/rs-keep/u')
    shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT)
    _main()
    if keep:
        shutil.rmtree(OUT + '/data'); shutil.move('/tmp/rs-keep/data', OUT + '/data')
        if os.path.isdir('/tmp/rs-keep/u'): shutil.rmtree(OUT + '/img/u', ignore_errors=True); shutil.move('/tmp/rs-keep/u', OUT + '/img/u')

def _main():
    for f in ('site.css', 'site.js', 'estimate.js', 'blog.js', 'prices.json', 'print.js', 'account.js'):
        os.makedirs(OUT + '/assets', exist_ok=True); shutil.copy(f'{HERE}/assets/{f}', OUT + '/assets/')
    css = open(OUT + '/assets/site.css').read()
    css = css.replace('.media svg{width:min(70vw,340px);height:auto;margin:0 auto 34px}', '.media img.static-logo{width:min(70vw,340px);height:auto;margin:0 auto 34px}')
    css = css.replace('.anim .media svg{display:none}', '.anim .media img.static-logo{display:none}')
    css = css.replace('.final svg{width:150px;margin:0 auto 34px}', '.final img{width:150px;margin:0 auto 34px}')
    css = css.replace('.brand svg{width:46px;height:49px}', '').replace('.media img.poster{display:none}\n', '')
    assert 'static-logo' in css and '.final img' in css
    open(OUT + '/assets/site.css', 'w').write(css)
    os.makedirs(OUT + '/api'); os.makedirs(OUT + '/data')
    for f in glob.glob(HERE + '/api/*.php'): shutil.copy(f, OUT + '/api/')
    os.makedirs(OUT + '/admin')
    for f in ('admin.css', 'admin.js'): shutil.copy(f'{HERE}/admin/{f}', OUT + '/admin/')
    open(OUT + '/admin/.htaccess', 'w').write('# the admin page itself is never cached, so panel updates show up straight away\n<Files "index.html">\n<IfModule mod_expires.c>\nExpiresActive Off\n</IfModule>\n<IfModule mod_headers.c>\nHeader always set Cache-Control "no-store"\n</IfModule>\n</Files>\n')
    open(OUT + '/admin/index.html', 'w').write(open(HERE + '/admin/index.html').read().replace('__V__', V))
    if os.path.exists(OUT + '/api/admin_setup.php'): os.remove(OUT + '/api/admin_setup.php')
    if '--admin-setup' in sys.argv:
        import secrets, time
        tok = secrets.token_hex(24)
        open(OUT + '/api/admin_setup.php', 'w').write("<?php\n// One-time owner setup. Only the hash of the link is kept here; it stops working once an owner exists.\nreturn array('hash' => '%s', 'expires' => %d);\n" % (hashlib.sha256(tok.encode()).hexdigest(), int(time.time()) + 72 * 3600))
        open('/home/claude/admin-setup-link.txt', 'w').write(DOMAIN + '/admin/#invite=' + tok + '\n')
    open(OUT + '/data/.htaccess', 'w').write('Require all denied\n')
    open(OUT + '/data/index.html', 'w').write('')
    shutil.copy('/home/claude/logo-in/logo.svg', OUT + '/logo.svg')
    os.makedirs(OUT + '/hero')
    for f in glob.glob('/home/claude/frames/f-*.webp'): shutil.copy(f, OUT + '/hero/')
    os.makedirs(OUT + '/hero-hd')
    for f in glob.glob('/home/claude/fr_1600/f-*.webp'): shutil.copy(f, OUT + '/hero-hd/')
    frames = build_home()
    hero = open(HERE + '/assets/hero.js').read().replace('%%COUNT%%', str(frames)); open(OUT + '/assets/hero.js', 'w').write(hero)
    build_services_index()
    for s in SERVICES: build_service(s)
    for l in LOCATIONS: build_location(l)
    for a in AREA_PAGES: build_area(a)
    build_areas_hub()
    build_about(); build_certs(); build_contact(); build_estimate(); build_blog()
    for p in POSTS: build_post(p)
    build_account(); build_404()
    json.dump({'build': hashlib.sha1(json.dumps(EDIT_BASE, sort_keys=True).encode()).hexdigest()[:12] + '-' + V, 'pages': EDIT_BASE}, open(OUT + '/api/edit_base.json', 'w'), ensure_ascii=False)
    os.makedirs(OUT + '/img/u', exist_ok=True); open(OUT + '/img/u/index.html', 'w').write('')
    import redirects
    _existing = {d for d in os.listdir(OUT)}
    _old, _map = redirects.rules(_existing)
    _host = '# certificate checks pass straight through\nRewriteRule ^\\.well-known/ - [L]\n# one address: www goes to the bare domain\nRewriteCond %{HTTP_HOST} ^www\\.(.+)$ [NC]\nRewriteRule ^ https://%1%{REQUEST_URI} [R=301,L]\n'
    if '--redirect-staging' in sys.argv:
        _host += '# the old test address now points at the real domain\nRewriteCond %{HTTP_HOST} ^reliable\\.satingraphic\\.ca$ [NC]\nRewriteRule ^ ' + DOMAIN + '%{REQUEST_URI} [R=301,L]\n'
    HTACCESS2 = HTACCESS.replace('@@OLD@@', _old).replace('@@HOST@@', _host)
    for _t in set(_map.values()):
        assert os.path.exists(OUT + _t + 'index.html'), _t
    open(OUT + '/.htaccess', 'w').write(HTACCESS2)
    if STAGING:
        open(OUT + '/robots.txt', 'w').write('User-agent: *\nDisallow: /\n')
    else:
        open(OUT + '/robots.txt', 'w').write(f'User-agent: *\nAllow: /\nDisallow: /api/\nDisallow: /data/\nDisallow: /admin/\n\nSitemap: {DOMAIN}/sitemap.xml\n')
    import datetime; TODAY = datetime.date.today().isoformat()
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'  <url><loc>{DOMAIN}{p}</loc><lastmod>{TODAY}</lastmod><priority>{pr}</priority></url>\n' for p, pr in PAGES) + '</urlset>\n'
    open(OUT + '/sitemap.xml', 'w').write(sm)
    print('pages', len(PAGES), 'staging', STAGING)
    for w in warnings: print('WARN', w)

main()
