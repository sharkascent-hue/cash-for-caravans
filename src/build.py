#!/usr/bin/env python3
"""Builds the Cash for Caravans site: one folder per page, sharing
assets/style.css, assets/site.js and the partials in this folder.

Run from anywhere:  python3 cashforcaravans/src/build.py
Contact details live in assets/site.js (CONFIG).
"""
import json
import os
import re

SRC = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(SRC)


def _ver(rel):
    """Short content hash, added as ?v= so browsers fetch new CSS/JS after every change."""
    import hashlib
    with open(os.path.join(OUT, rel), 'rb') as f:
        return hashlib.sha1(f.read()).hexdigest()[:8]


CSS_V = _ver('assets/style.css')
JS_V = _ver('assets/site.js')


def part(name):
    with open(os.path.join(SRC, name + '.html')) as f:
        return f.read()


QUOTE_URL = '/get-a-quote/'

NAV = [
    ('/how-it-works/', 'How it works'),
    ('/what-we-buy/', 'What we buy'),
    ('/why-sell-to-us/', 'Why us'),
    ('/areas/', 'Areas'),
    ('/recent-purchases/', 'Recent buys'),
    ('/faqs/', 'FAQs'),
    ('/contact/', 'Contact'),
]

SPRITE = part('sprite')
HERO = part('hero')
_left, _quote = HERO.split('    <div class="quote" id="quote">', 1)
QUOTE_CARD = '<div class="quote" id="quote">' + _quote.rsplit('  </div>\n</section>', 1)[0]
HERO_LEFT = _left.split('<div class="wrap">', 1)[1].strip()
STRIP = part('strip')
HOW = part('how')
BUY = part('buy')
WHY = part('why')
FAQ = part('faq')
CTA = part('cta')
MBAR = part('mbar')


def inner(html, start, end_marker='</section>'):
    """Content of a section after its heading block (for reuse on inner pages)."""
    return html


def head(title, desc, extra=''):
    return f'''<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="#0f1d40">
<link rel="icon" type="image/png" sizes="96x96" href="/favicon-96.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta property="og:type" content="website">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="/og-image.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@600;700;800&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/style.css?v={CSS_V}">
{extra}</head>
<body>
'''


def header():
    links = '\n'.join(f'      <a href="{u}">{t}</a>' for u, t in NAV)
    return f'''<div class="top">
  <div class="wrap">
    <span><svg><use href="#i-pin"/></svg>Buying caravans across England &amp; Wales</span>
    <span class="hide-s"><svg><use href="#i-clock"/></svg>Open 7 days a week</span>
    <span><svg><use href="#i-cash"/></svg>Paid before we tow</span>
  </div>
</div>

<header class="nav" id="nav">
  <div class="wrap">
    <a class="brand" href="/" aria-label="Cash for Caravans UK Ltd, home"><img src="/logo.png" alt="Cash for Caravans UK Ltd" width="1117" height="192"></a>
    <nav class="links" id="links" aria-label="Main">
{links}
      <a class="btn" href="{QUOTE_URL}">Free quote</a>
    </nav>
    <button class="menu-btn" id="menuBtn" aria-label="Open menu" aria-expanded="false" aria-controls="links">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><path d="M4 7h16M4 12h16M4 17h16"/></svg>
    </button>
  </div>
</header>
'''


def footer():
    explore = ''.join(f'<li><a href="{u}">{t if t != "Why us" else "Why sell to us"}</a></li>' for u, t in NAV)
    return f'''<footer>
  <div class="wrap">
    <div>
      <div class="f-logo"><img src="/logo.png" alt="Cash for Caravans UK Ltd" width="1117" height="192" loading="lazy"></div>
      <p>Caravan buyers paying fair cash prices for touring caravans, static caravans and motorhomes, with free collection anywhere in England and Wales.</p>
    </div>
    <div>
      <h3>Explore</h3>
      <ul><li><a href="/">Home</a></li>{explore}<li><a href="/privacy/">Privacy policy</a></li></ul>
    </div>
    <div>
      <h3>Get in touch</h3>
      <ul>
        <li class="js-call-li" hidden><a class="js-call-plain" href="/contact/"></a></li>
        <li class="js-wa-li" hidden><a class="js-wa-plain" href="/contact/">WhatsApp us</a></li>
        <li class="js-mail-li" hidden><a class="js-mail" href="/contact/"></a></li>
        <li><a href="https://www.facebook.com/profile.php?id=61597179926311" target="_blank" rel="noopener">Facebook</a></li>
        <li><a href="{QUOTE_URL}">Request a free valuation</a></li>
        <li>Open 7 days, 8am to 8pm</li>
      </ul>
    </div>
  </div>
  <div class="f-bottom">
    <div class="wrap">
      <span>&copy; <span id="yr"></span> Cash for Caravans UK Ltd. All rights reserved.</span>
      <a class="credit" href="https://almlabmarketing.com/" target="_blank" rel="noopener">Website by <img src="https://almlabmarketing.com/almlab-credit.png" alt="AlmLab" loading="lazy"></a>
    </div>
  </div>
</footer>
'''


def links_to_pages(html):
    """Section partials were written for one page; point them at real pages."""
    html = html.replace('href="#quote"', f'href="{QUOTE_URL}"')
    html = html.replace('href="#how"', 'href="/how-it-works/"')
    return html


def page_hero(eyebrow, h1, lead, crumb):
    return f'''<section class="page-hero">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a><span aria-hidden="true">/</span><span aria-current="page">{crumb}</span></nav>
    <span class="eyebrow">{eyebrow}</span>
    <h1>{h1}</h1>
    <p>{lead}</p>
    <div class="hero-ctas">
      <a class="btn" href="{QUOTE_URL}">Get my free valuation <svg><use href="#i-arrow"/></svg></a>
      <a class="btn ghost-w js-call" href="/contact/" hidden><svg><use href="#i-phone"/></svg><span class="js-phone-text">Call us</span></a>
    </div>
  </div>
</section>
'''


def more(url, label):
    return f'<div class="more reveal"><a class="btn ghost" href="{url}">{label} <svg><use href="#i-arrow"/></svg></a></div>'


def with_more(section_html, url, label):
    """Append a 'read more' button inside a section's .wrap."""
    i = section_html.rindex('  </div>\n</section>')
    return section_html[:i] + '    ' + more(url, label) + '\n' + section_html[i:]


def strip_ids(html):
    return re.sub(r'(<section class="[^"]*") id="[^"]*"', r'\1', html)


def write(path, title, desc, body, extra_head=''):
    html = (head(title, desc, extra_head) + SPRITE + '\n' + header() +
            '\n<main id="top">\n' + body + '\n' + links_to_pages(CTA) + '</main>\n\n' + footer() +
            '\n' + links_to_pages(MBAR) + '\n<script src="/assets/site.js?v=' + JS_V + '"></script>\n</body>\n</html>\n')
    d = os.path.join(OUT, path)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, 'index.html'), 'w') as f:
        f.write(html)


LD = {
    "@context": "https://schema.org",
    "@type": "LocalBusiness",
    "name": "Cash for Caravans UK Ltd",
    "telephone": "+447842063275",
    "email": "cashforcaravansuk1@gmail.com",
    "description": "We buy touring caravans, static caravans and motorhomes for cash across England and Wales, with free collection.",
    "image": "/og-image.jpg",
    "areaServed": ["England", "Wales"],
    "openingHours": "Mo-Su 08:00-20:00",
    "sameAs": ["https://www.facebook.com/profile.php?id=61597179926311"],
}

# ---------------------------------------------------------------- Recent purchases
# Newest first. To add one: put a photo in assets/purchases/ and add a line here.
# 'where' is optional (e.g. 'Cardiff'); leave it '' if not known.
PURCHASES = [
    {'img': '/assets/purchases/ace-award.jpg', 'title': 'Ace Award', 'kind': 'Touring caravan',
     'when': 'December 2026', 'where': 'Blackpool'},
    {'img': '/assets/purchases/ace-jubilee.jpg', 'title': 'Ace Jubilee', 'kind': 'Touring caravan',
     'when': 'December 2026', 'where': ''},
    {'img': '/assets/purchases/bailey-senator.jpg', 'title': 'Bailey Senator', 'kind': 'Touring caravan',
     'when': 'December 2026', 'where': 'London'},
    {'img': '/assets/purchases/ace-celebration.jpg', 'title': 'Ace Celebration', 'kind': 'Touring caravan',
     'when': 'December 2026', 'where': ''},
]


def purchase_card(x):
    where = f' &middot; {x["where"]}' if x['where'] else ''
    return f'''<article class="buy-card reveal">
  <div class="buy-img"><img src="{x['img']}" alt="{x['title']} {x['kind'].lower()} we bought" loading="lazy" width="900" height="675"><span class="sold">Bought</span></div>
  <div class="buy-body"><span class="buy-kind">{x['kind']}</span><h3>{x['title']}</h3><p>Bought {x['when']}{where}. Collected free, paid on the spot.</p></div>
</article>'''


def recent_strip():
    cards = ''.join(purchase_card(x) for x in PURCHASES[:3])
    return f'''<section class="sec recent-home">
  <div class="wrap">
    <div class="sec-head center reveal">
      <span class="eyebrow">Recently bought</span>
      <h2>Caravans we've just bought</h2>
    </div>
    <div class="buy-grid">{cards}</div>
    <div class="more reveal"><a class="btn ghost" href="/recent-purchases/">See all recent buys <svg><use href="#i-arrow"/></svg></a></div>
  </div>
</section>
'''


# ---------------------------------------------------------------- Home
home_hero = f'''<section class="hero">
  <div class="wrap">
    {HERO_LEFT.replace('href="#how"', 'href="/how-it-works/"')}
    {QUOTE_CARD}
  </div>
</section>
'''
home = home_hero + '\n' + STRIP + '\n' + recent_strip()
write('.', 'Sell My Caravan for Cash | England & Wales | Cash for Caravans UK Ltd',
      'Sell your touring caravan, static caravan or motorhome for cash anywhere in England and Wales. Free valuation, free collection and payment before we tow it away.',
      strip_ids(home),
      '<script type="application/ld+json">' + json.dumps(LD) + '</script>\n')


def section(cls, eyebrow, h2, lead, content, center=True):
    c = ' center' if center else ''
    lead_html = f'<p>{lead}</p>' if lead else ''
    return f'''<section class="sec {cls}">
  <div class="wrap">
    <div class="sec-head{c} reveal">
      <span class="eyebrow">{eyebrow}</span>
      <h2>{h2}</h2>
      {lead_html}
    </div>
    {content}
  </div>
</section>
'''


def body_of(html):
    """Return what follows the .sec-head block in a partial (the main content)."""
    after = html.split('</div>', 1)[1]  # end of sec-head
    return after.rsplit('  </div>\n</section>', 1)[0]


def checklist(items):
    li = ''.join(f'<li><svg><use href="#i-check"/></svg><span>{i}</span></li>' for i in items)
    return f'<ul class="checklist">{li}</ul>'


def tiles(items):
    out = ''.join(f'<div class="tile reveal"><div class="ic"><svg><use href="#{ic}"/></svg></div><h3>{t}</h3><p>{d}</p></div>' for ic, t, d in items)
    return f'<div class="tiles">{out}</div>'


# ---------------------------------------------------------------- How it works
how = (page_hero('How it works', 'Selling your caravan, step by step',
                 'From your first message to money in your account, usually within a couple of days. Here\'s exactly what happens.',
                 'How it works') +
       section('', 'Three simple steps', 'Quote, agree, get paid', '', body_of(HOW)) +
       section('buy-sec', 'Before we arrive', 'What to have ready', 'Nothing here is essential to get a quote, but having it to hand on collection day makes things quicker.',
               '<div class="two reveal">' + checklist([
                   'Your CRiS document (touring caravans) or V5C logbook (motorhomes)',
                   'Photo ID, such as a driving licence or passport',
                   'All keys, including door, locker and hitch lock keys',
                   'Service history and any habitation check paperwork',
                   'Manuals and accessories you\'re including, such as the awning or motor mover remote',
                   'Your finance agreement number, if there\'s money still owed',
               ]) + '<div class="note"><h3>Missing something?</h3><p>Lost paperwork or a spare key doesn\'t usually stop a sale. Just mention it when you ask for a quote so there are no surprises on the day.</p></div></div>') +
       section('', 'On the day', 'What happens on collection day', '',
               tiles([
                   ('i-clock', 'We arrive on time', 'We turn up at the time we agreed, at your home, storage yard or holiday park.'),
                   ('i-shield', 'Quick inspection', 'A short look over the caravan to check it matches the description. No surprises, no haggling over small things.'),
                   ('i-cash', 'You get paid', 'We pay by bank transfer and wait until it\'s in your account.'),
                   ('i-truck', 'We tow it away', 'We hitch up and take it away. You don\'t need to move it or prepare it.'),
               ])))
write('how-it-works', 'How It Works | Sell Your Caravan for Cash | Cash for Caravans',
      'How selling your caravan to Cash for Caravans works: free quote, agreed price, free collection and payment before we tow it away.',
      how)

# ---------------------------------------------------------------- What we buy
what = (page_hero('What we buy', 'Any caravan, any condition',
                  'Touring caravans, static caravans and motorhomes, from nearly new to well past their best.',
                  'What we buy') +
        section('buy-sec', 'Caravans we buy', 'Touring, static and motorhomes', '', body_of(BUY)) +
        section('', 'Makes we buy', 'All the popular makes, and the rest', 'If your make isn\'t listed, get in touch anyway. We\'ll still make you an offer.',
                '<div class="area-list makes reveal">' + ''.join(f'<span>{m}</span>' for m in [
                    'Bailey', 'Swift', 'Elddis', 'Coachman', 'Lunar', 'Adria', 'Sprite', 'Compass', 'Buccaneer',
                    'Sterling', 'Abbey', 'Ace', 'Hobby', 'Knaus', 'Fendt', 'Tabbert', 'Xplore', 'Willerby',
                    'ABI', 'Atlas', 'Pemberton', 'Regal', 'Auto-Trail', 'Autosleeper', 'Hymer', 'Burstner']) + '</div>') +
        section('buy-sec', 'Your price', 'What affects what we pay', 'Every caravan is different. These are the things that make the biggest difference to our offer.',
                tiles([
                    ('i-clock', 'Age and model', 'Newer models and popular layouts are always in demand.'),
                    ('i-shield', 'Condition', 'Damp readings, bodywork and interior wear all play a part.'),
                    ('i-check', 'Service history', 'A full history with recent habitation checks adds value.'),
                    ('i-bolt', 'Extras', 'Motor movers, awnings, solar panels and trackers can increase the price.'),
                    ('i-pound', 'Time of year', 'Spring and early summer are usually the best time to sell.'),
                    ('i-cash', 'Finance owed', 'We settle it with your lender and pay you the difference.'),
                ])))
write('what-we-buy', 'What We Buy | Touring, Static Caravans & Motorhomes | Cash for Caravans',
      'We buy touring caravans, static caravans and motorhomes in any condition across England and Wales, including damp, damaged and with finance owed.',
      what)

# ---------------------------------------------------------------- Why sell to us
why = (page_hero('Why sell to us', 'Quicker than a dealer. Easier than a private sale.',
                 'Selling privately can take weeks of messages and viewings. Part-exchange often means a low price. We\'re the fast, fair middle ground.',
                 'Why sell to us') +
       section('', 'Our promise', 'What you can count on', '',
               tiles([
                   ('i-bolt', 'Fast quote', 'Usually the same day you get in touch.'),
                   ('i-truck', 'Free collection', 'From your drive, storage or site, anywhere in England and Wales.'),
                   ('i-pound', 'Paid before we tow', 'Money in your account before your caravan leaves.'),
                   ('i-shield', 'No fees', 'No adverts to pay for and no deductions. The price we agree is what you get.'),
                   ('i-chat', 'Honest and direct', 'You deal with us directly. No brokers, no middlemen.'),
                   ('i-check', 'Any condition', 'Damp, damage, old or unwanted. We\'ll still make you an offer.'),
               ])) +
       section('buy-sec', 'Compare', 'Your options, side by side', '', body_of(WHY)))
write('why-sell-to-us', 'Why Sell Your Caravan to Us | Cash for Caravans UK Ltd',
      'Compare selling your caravan to Cash for Caravans with a private sale or dealer part-exchange: paid on the day, free collection, no fees.',
      why)

# ---------------------------------------------------------------- Areas
REGIONS = [
    ('London', 'North, South, East and West London, and every borough in between'),
    ('South East', 'Kent, Surrey, Sussex, Hampshire, Berkshire, Oxfordshire, Buckinghamshire'),
    ('South West', 'Cornwall, Devon, Somerset, Dorset, Wiltshire, Gloucestershire, Bristol'),
    ('East of England', 'Essex, Hertfordshire, Bedfordshire, Cambridgeshire, Norfolk, Suffolk'),
    ('East Midlands', 'Nottinghamshire, Derbyshire, Leicestershire, Lincolnshire, Northamptonshire'),
    ('West Midlands', 'Staffordshire, Warwickshire, Worcestershire, Shropshire, Herefordshire'),
    ('Yorkshire &amp; the Humber', 'Leeds, Sheffield, York, Hull, Bradford, North Yorkshire'),
    ('North West', 'Manchester, Liverpool, Lancashire, Cheshire, Cumbria and the Lakes'),
    ('North East', 'Newcastle, Sunderland, Durham, Northumberland, Teesside'),
    ('Wales', 'Cardiff, Swansea, Newport, Pembrokeshire, Powys, North Wales'),
]
region_cards = ''.join(f'<div class="region reveal"><svg><use href="#i-pin"/></svg><div><h3>{r}</h3><p>{t}</p></div></div>' for r, t in REGIONS)
areas = (page_hero('Areas we cover', 'We cover all of England &amp; Wales',
                   'Wherever your caravan is, from Cornwall to Northumberland and right across Wales, we\'ll come to you and collect it for free.',
                   'Areas') +
         section('', 'Nationwide collection', 'Every region of England and Wales', 'Homes, storage yards, seasonal pitches and holiday parks. If it\'s in England or Wales, we can collect it.',
                 '<div class="regions">' + region_cards + '</div>') +
         section('buy-sec', 'Good to know', 'Collection anywhere, at no cost', '',
                 '<div class="note wide reveal"><p>Collection is free wherever you are in England and Wales. Just add your postcode to the quote form so we can plan the trip. We don\'t currently collect in Scotland or Northern Ireland.</p><div class="hero-ctas"><a class="btn" href="/get-a-quote/">Get my free valuation <svg><use href="#i-arrow"/></svg></a></div></div>'))
write('areas', 'Areas We Cover | Caravans Bought Across England & Wales',
      'We buy caravans anywhere in England and Wales, from London and the South West to the North East and Wales, with free collection.',
      areas)

# ---------------------------------------------------------------- Recent purchases page
recent = (page_hero('Recent buys', 'Caravans we\'ve recently bought',
                    'Real caravans from real sellers. Every one collected for free and paid for before we towed it away.',
                    'Recent buys') +
          section('', 'Latest purchases', 'Just bought', 'Could yours be next? Get a free, no-obligation quote in about 60 seconds.',
                  '<div class="buy-grid">' + ''.join(purchase_card(x) for x in PURCHASES) + '</div>'))
write('recent-purchases', 'Recent Purchases | Caravans We\'ve Bought | Cash for Caravans UK Ltd',
      'See caravans we\'ve recently bought across England and Wales. Free collection and payment before we tow.',
      recent)

# ---------------------------------------------------------------- FAQs
extra_faq = ''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in [
    ('Can you collect from a storage yard or holiday park?', 'Yes. We collect from homes, storage yards, seasonal pitches and holiday parks. Just let us know the site so we can arrange access with them.'),
    ('Do I need to be there on collection day?', 'Ideally, yes, so we can complete the paperwork and payment with you. If that\'s difficult, talk to us and we\'ll find a way that works.'),
    ('Do you check the caravan\'s history?', 'Yes. We check every caravan for outstanding finance and theft records using its chassis number (VIN). It protects you as well as us.'),
    ('Will you buy my caravan if it\'s very old?', 'Very likely. Older caravans can still have value, and we buy plenty that dealers won\'t take. Tell us about it and we\'ll give you an honest answer.'),
])
faq_body = body_of(FAQ).replace('</details>\n    </div>', '</details>' + extra_faq + '\n    </div>', 1)
faqs = (page_hero('FAQs', 'Your questions, answered',
                  'Everything you need to know about selling your caravan to us. Can\'t find your answer? Give us a call.',
                  'FAQs') +
        section('faq-sec', 'FAQs', 'Common questions', '', faq_body))
write('faqs', 'FAQs | Selling Your Caravan | Cash for Caravans UK Ltd',
      'Answers to common questions about selling your caravan: valuations, collection, payment, finance, paperwork and damaged caravans.',
      faqs)

# ---------------------------------------------------------------- Get a quote
quote = f'''<section class="page-hero slim">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a><span aria-hidden="true">/</span><span aria-current="page">Get a quote</span></nav>
    <span class="eyebrow">Free valuation</span>
    <h1>Get your free caravan quote</h1>
    <p>Takes about 60 seconds. No obligation, no hard sell.</p>
  </div>
</section>
<section class="sec quote-page">
  <div class="wrap">
    {QUOTE_CARD}
    <aside class="quote-aside reveal">
      <h2>What happens next?</h2>
      <ol class="next">
        <li><b>We review your details</b><span>Usually within a few hours, 7 days a week.</span></li>
        <li><b>We call you with an offer</b><span>A fair, no-obligation price for your caravan.</span></li>
        <li><b>We collect and pay</b><span>At a time to suit you, paid before we tow.</span></li>
      </ol>
      <div class="note">
        <h3>Prefer to talk?</h3>
        <p>Give us a call or send a WhatsApp with a few photos.</p>
        <div class="hero-ctas">
          <a class="btn js-call" href="/contact/" hidden><svg><use href="#i-phone"/></svg><span class="js-phone-text">Call us</span></a>
          <a class="btn ghost js-wa" href="/contact/" hidden><svg><use href="#i-wa"/></svg>WhatsApp</a>
        </div>
      </div>
    </aside>
  </div>
</section>
'''
write('get-a-quote', 'Get a Free Caravan Valuation | Cash for Caravans UK Ltd',
      'Get a free, no-obligation valuation for your touring caravan, static caravan or motorhome. Free collection across England and Wales.',
      quote)

# ---------------------------------------------------------------- Contact
contact = (page_hero('Contact us', 'Get in touch',
                     'Call, WhatsApp or send us your caravan details. We\'re open 7 days a week.',
                     'Contact') +
           '''<section class="sec">
  <div class="wrap">
    <div class="contact-grid">
      <div class="ccard reveal js-call-card" hidden><div class="ic"><svg><use href="#i-phone"/></svg></div><h3>Call us</h3><p>The quickest way to get a price.</p><a class="big js-call-plain" href="/contact/"></a></div>
      <div class="ccard reveal js-wa-card" hidden><div class="ic"><svg><use href="#i-wa"/></svg></div><h3>WhatsApp</h3><p>Send a few photos and we'll reply with an offer.</p><a class="big js-wa-plain" href="/contact/">Message us</a></div>
      <div class="ccard reveal js-mail-card" hidden><div class="ic"><svg><use href="#i-chat"/></svg></div><h3>Email</h3><p>We'll get back to you the same day.</p><a class="big js-mail" href="/contact/"></a></div>
      <div class="ccard reveal"><div class="ic"><svg><use href="#i-fb"/></svg></div><h3>Facebook</h3><p>Follow us to see the caravans we've bought.</p><a class="big" href="https://www.facebook.com/profile.php?id=61597179926311" target="_blank" rel="noopener">Find us on Facebook</a></div>
      <div class="ccard reveal"><div class="ic"><svg><use href="#i-clock"/></svg></div><h3>Opening hours</h3><p>Monday to Sunday</p><span class="big">8am to 8pm</span></div>
      <div class="ccard reveal"><div class="ic"><svg><use href="#i-pin"/></svg></div><h3>Where we cover</h3><p>All of England and Wales, with free collection.</p><a class="big" href="/areas/">Areas we cover</a></div>
      <div class="ccard reveal"><div class="ic"><svg><use href="#i-pound"/></svg></div><h3>Free quote</h3><p>Fill in our 60-second form and we'll call you back.</p><a class="big" href="/get-a-quote/">Get a quote</a></div>
    </div>
  </div>
</section>
''')
write('contact', 'Contact Us | Cash for Caravans UK Ltd',
      'Contact Cash for Caravans UK Ltd to sell your caravan. Call or WhatsApp us, open 7 days a week, 8am to 8pm.',
      contact)

# ---------------------------------------------------------------- Privacy
with open(os.path.join(SRC, 'privacy-body.html')) as f:
    privacy_body = f.read()
privacy = (f'''<section class="page-hero slim">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a><span aria-hidden="true">/</span><span aria-current="page">Privacy policy</span></nav>
    <h1>Privacy policy</h1>
    <p>Last updated: November 2026</p>
  </div>
</section>
<section class="sec"><div class="wrap prose">
''' + privacy_body + '</div></section>\n')
write('privacy', 'Privacy Policy | Cash for Caravans UK Ltd',
      'How Cash for Caravans UK Ltd collects, uses and protects your personal information.',
      privacy, '<meta name="robots" content="noindex">\n')

# ---------------------------------------------------------------- 404 + sitemap
write('404', 'Page not found | Cash for Caravans UK Ltd', 'Page not found.',
      page_hero('Page not found', 'Sorry, that page has moved', 'The page you were looking for isn\'t here. Try the home page or get a quote below.', '404'),
      '<meta name="robots" content="noindex">\n')
import shutil
shutil.copy(os.path.join(OUT, '404', 'index.html'), os.path.join(OUT, '404.html'))  # Vercel / Cloudflare Pages 404
print('built', [p for p, _ in NAV] + ['/', '/get-a-quote/', '/privacy/', '/404/'])
