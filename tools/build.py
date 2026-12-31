#!/usr/bin/env python3
"""Builds every page of hashrate-reserve.shop into plain HTML files.

Run from the repo root:  python3 tools/build.py
Edit the settings and machine list below, run the script, then commit the result.
"""
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "Bitcoin Hashrate Reserve"
DOMAIN = "hashrate-reserve.shop"

# ---- Settings to fill in before the shop opens -------------------------------
CONTACT_EMAIL = "finchly6819@hashrate-reserve.shop"
SELL_ENABLED = False        # True brings back the Sell page, its menu link and every mention of it
SELL_FORM_URL = "https://docs.google.com/forms/d/e/1FAIpQLSe4_5IUXlLhsTw_6vuwOPwTtZD0_LIXpIt_vXqVzehCOKks4Q/viewform"
SELL_FORM_HEIGHT = 1812    # height in pixels from the Google Forms embed code
PRELAUNCH = True            # True shows "Opening soon" and "Coming soon". Set False on opening day.
PAY_URL = "https://pay.hashrate-reserve.shop"

MACHINES = [
    {
        "slug": "hs-box",
        "name": "Goldshell HS-Box",
        "short": "HS-Box",
        "tagline": "A quiet desktop miner that runs from one power cable.",
        "noise": "35 dB",
        "noise_is_stock": True,
        "watts": 130,
        # Goldshell's figure for BLAKE2b mode. The same box draws 230 W in HNS mode, so supplies are sized for 230 W.
        "watts_note": "130 W on BLAKE2b, give or take 5%. The same box draws 230 W in HNS mode.",
        "psu_note": "It draws about 130 W on BLAKE2b, but the supply sizing below allows for the 230 W it can draw in HNS mode, so one supply covers either mode.",
        "min_psu": 290,
        "condition": "Used and tested",
        "psu_included": False,
    },
    {
        "slug": "kd-box",
        "name": "Goldshell KD-Box",
        "short": "KD-Box",
        "tagline": "A small-case miner that runs from one power cable.",
        "noise": "~50-55 dB",
        "software": "Converted to mine BLAKE2b, and fully set up with our free Crossbill Mining Dashboard before we sell it",
        "managing": "With Crossbill Mining Dashboard or any other tool you prefer. The original Goldshell page no longer controls it",
        "noise_is_stock": False,
        "watts": 205,
        "min_psu": 260,
        "condition": "Used and tested",
        "psu_included": False,
    },
]
# ------------------------------------------------------------------------------

NAV = [
    ("/shop/", "Shop"),
    *([("/sell/", "Sell")] if SELL_ENABLED else []),
    ("/start/", "Start here"),
    ("/guides/", "Guides"),
    ("/faq/", "Support"),
]


PAGES = []  # every page a search engine should know about, for sitemap.xml


def page(path, title, description, body, current="", scripts=(), frames="", referrer="", noindex=False, file=None):
    if path == "sell/" and not SELL_ENABLED:
        # The Sell page is switched off: make sure no old copy stays published.
        old = ROOT / "sell" / "index.html"
        if old.exists():
            old.unlink()
            old.parent.rmdir()
        return
    cur = ' aria-current="page"'
    nav = "".join(
        f'<li><a href="{href}"{cur if href == current else ""}>{label}</a></li>'
        for href, label in NAV
    )
    full_title = SITE if path == "" and not file else f"{title} | {SITE}"
    notice = (
        "Store Opening January 4th, 2027"
        if PRELAUNCH
        else "The store is now live"  # shop.js adds whether orders are being taken right now
    )
    # Only this site's own files may run, and pages may only talk to the shop's payment service.
    csp = (
        f"default-src 'self'; connect-src {PAY_URL}; img-src 'self' data: {PAY_URL}; "
        "style-src 'self' 'unsafe-inline'; script-src 'self'; base-uri 'self'; form-action 'self'; "
        + (f"frame-src {frames}" if frames else "frame-src 'none'")
    )
    # Order pages are private, so visits to them are never counted.
    counted = () if path == "order/" else ("visits.js",)
    script_tags = "".join(f'<script src="/assets/{name}" defer></script>\n' for name in ("shop.js", *counted, *scripts))
    referrer_tag = f'<meta name="referrer" content="{referrer}">\n' if referrer else ""
    if noindex:
        referrer_tag += '<meta name="robots" content="noindex">\n'
    else:
        PAGES.append(path)
    html = f"""<!DOCTYPE html>
<html lang="en" data-prelaunch="{1 if PRELAUNCH else 0}"{' data-page="/404"' if file else ''}>
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="{csp}">
{referrer_tag}
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(full_title)}</title>
<meta name="description" content="{escape(description)}">
<meta property="og:title" content="{escape(full_title)}">
<meta property="og:description" content="{escape(description)}">
<meta property="og:type" content="website">
{'' if file else f'<meta property="og:url" content="https://{DOMAIN}/{path}">'}
<meta property="og:image" content="https://{DOMAIN}/assets/img/hashrate-reserve-3.jpeg">
{'' if file else f'<link rel="canonical" href="https://{DOMAIN}/{path}">'}
<link rel="icon" href="/assets/img/hashrate-reserve-1.jpeg" type="image/jpeg">
<link rel="preload" href="/assets/fonts/archivo.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/site.css">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
{f'<p class="notice"{"" if PRELAUNCH else ' id="live-notice"'}>{notice}</p>' if notice else ""}
{'' if path == "order/" else '<p class="offer-bar" id="offer-bar" role="status" hidden></p>'}
<header class="top">
  <div class="wrap top-row">
    <a class="brand" href="/"><img src="/assets/img/hashrate-reserve-2.jpeg" width="473" height="173" alt="{SITE}"></a>
    <nav aria-label="Main"><ul class="nav">{nav}</ul></nav>
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="foot">
  <div class="wrap foot-row">
    <div>
      <p class="foot-name">{SITE}</p>
      <p>Mining machines for Bitcoin on BLAKE2b.</p>
    </div>
    <ul>
      <li><a href="/shipping-returns/">Shipping and returns</a></li>
      <li><a href="/faq/">FAQ</a></li>
      <li><a href="/contact/">Contact</a></li>
    </ul>
    <ul>
      <li><a href="/terms/">Terms</a></li>
      <li><a href="/privacy/">Privacy</a></li>
    </ul>
    <ul>
      <li><a href="https://crossbillwallet.com">Crossbill Wallet</a></li>
      <li><a href="https://github.com/crossbill-wallet/kdbox-dashboard">Crossbill Mining Dashboard</a></li>
      <li><a href="https://swapsha.com">SwapSha</a></li>
    </ul>
  </div>
</footer>
{script_tags}</body>
</html>
"""
    out = ROOT / file if file else ROOT / path / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")


def guide_rows(html):
    """Lays a guide out across the full page: each heading on the left with its content beside it,
    and a KD-Box note next to the HS-Box note that follows it."""
    note = r'  <div class="unit-note">\n(?:(?!</div>).)*\n  </div>\n'
    html = re.sub(f"({note})({note})", r'  <div class="unit-pair">\n\1\2  </div>\n', html, flags=re.S)
    head, *rows = html.split("  <h2>")
    out = [head]
    for row in rows:
        title, rest = row.split("</h2>\n", 1)
        out.append(f'  <div class="guide-row"><h2>{title}</h2>\n  <div class="guide-body">\n{rest}  </div></div>\n')
    return "".join(out)


def psu_line(m):
    return "PSU included" if m["psu_included"] else "PSU sold separately"


def machine(slug):
    return next(m for m in MACHINES if m["slug"] == slug)


def unit_row(slug, limit=0, heading=None, level="h2"):
    """A heading and a row of unit cards for one model. assets/shop.js fills the cards in from the shop's payment service."""
    m = machine(slug)
    title = heading or f"{m['short'].replace('-', ' ')} Machines"
    lim = f' data-limit="{limit}"' if limit else ""
    more = (
        f'<a class="text-link" href="/shop/#{slug}" data-units-more="{slug}" hidden>See all {m["short"]} units</a>'
        if limit else ""
    )
    return f"""<div class="unit-row" id="{slug}">
      <div class="row-head"><{level}>{title}</{level}>{more}</div>
      <ul class="grid units" data-units="{slug}"{lim} hidden></ul>
      <p class="units-note" data-units-note="{slug}" aria-live="polite">{"Coming soon" if PRELAUNCH else "Loading units"}</p>
      <noscript><p class="units-note">Turn on JavaScript to see the units for sale and to order.</p></noscript>
    </div>"""


UNIT_ROWS_NOTE = '<p class="fine units-foot">Prices are live and follow the market. Data: <a href="https://xbt.live">xbt.live</a>. Shipping is included. Power supplies are sold separately.</p>'


def contact_html():
    if CONTACT_EMAIL:
        return f'<a href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a>'
    return "a contact address that will be posted here before the shop opens"


SELL_CALLOUT = """<section class="wrap block" aria-labelledby="sell-title">
  <div class="callout">
    <div>
      <h2 id="sell-title">Have a machine to sell?</h2>
      <p>We buy KD-Box and HS-Box miners and pay in XBT.</p>
    </div>
    <a class="button quiet" href="/sell/">Sell your machine</a>
  </div>
</section>""" if SELL_ENABLED else ""
OPENING_FAQ = """  <h2>When does the shop open?</h2>
  <p>January 4th, 2027.</p>
""" if PRELAUNCH else ""
SELL_FAQ = """  <h2>Can I sell you my machine?</h2>
  <p>Yes. See <a href="/sell/">Sell your machine</a>.</p>
""" if SELL_ENABLED else ""
SELL_CONTACT = """  <p>Selling a machine? The details we need are on the <a href="/sell/">Sell</a> page.</p>
""" if SELL_ENABLED else ""
SELL_PRIVACY = """    <li>The <a href="/sell/">Sell</a> page shows a Google Form. Google's own privacy policy applies to that form and to anything you enter in it.</li>
""" if SELL_ENABLED else ""

# ---- Home --------------------------------------------------------------------
page(
    "",
    SITE,
    "Used, tested mining machines for Bitcoin on BLAKE2b.",
    f"""<section class="hero">
  <div class="wrap hero-row">
    <div>
      <h1>Mining machines for Bitcoin on BLAKE2b</h1>
      <p class="lede">Small footprint machines for your first shelf of hashrate. Priced and paid in XBT.</p>
      <p class="hero-actions"><a class="button" href="/shop/">Shop machines</a> <a class="text-link" href="/start/">New to mining? Start here</a></p>
    </div>
    <img class="hero-mark" src="/assets/img/hashrate-reserve-1.jpeg" width="390" height="390" alt="">
  </div>
</section>

<section class="band" id="machines" aria-label="Machines for sale">
  <div class="wrap">
    {unit_row("kd-box", limit=3)}
    {unit_row("hs-box", limit=3)}
    {UNIT_ROWS_NOTE}
  </div>
</section>

<section class="wrap block" aria-labelledby="steps-title">
  <h2 id="steps-title">From box to mining in three steps</h2>
  <ol class="steps">
    <li><h3>Pick a machine and a power supply</h3><p>Each model page lists exactly which power supplies fit it.</p></li>
    <li><h3>Plug in power and Ethernet</h3><p>One power cable and one network cable. No tools.</p></li>
    <li><h3>Point it at a pool and your wallet</h3><p>Enter a pool address and your own XBT address, then let it run.</p></li>
  </ol>
  <p><a class="text-link" href="/start/">Read the full getting started guide</a></p>
</section>

{SELL_CALLOUT}

<section class="wrap block" aria-labelledby="projects-title">
  <h2 id="projects-title">From the same workbench</h2>
  <ul class="projects">
    <li><a href="https://crossbillwallet.com">Crossbill Wallet</a><p>A wallet for XBT on iPhone and StartOS. A good place to receive what your machine earns.</p></li>
    <li><a href="https://github.com/crossbill-wallet/kdbox-dashboard">Crossbill Mining Dashboard</a><p>One screen for your KD-Box and HS-Box miners, running on your own StartOS server.</p></li>
    <li><a href="https://swapsha.com">SwapSha</a><p>A swap between Spamcoin (SHA256) and Bitcoin (BLAKE2b). In development.</p></li>
  </ul>
</section>""",
)

# ---- Shop --------------------------------------------------------------------
page(
    "shop/",
    "Shop",
    "All mining machines for sale at Bitcoin Hashrate Reserve.",
    f"""<section class="wrap block page-head">
  <h1>Shop</h1>
  <p class="lede">Every machine is listed as its own unit, with its own photos, test results and price.</p>
  <p>Model details and power supply options: <a href="/shop/kd-box/">KD-Box</a> and <a href="/shop/hs-box/">HS-Box</a>.</p>
</section>
<section class="band"><div class="wrap">
    {unit_row("kd-box")}
    {unit_row("hs-box")}
    {UNIT_ROWS_NOTE}
</div></section>""",
    current="/shop/",
)

# ---- Machine pages -----------------------------------------------------------
for m in MACHINES:
    page(
        f"shop/{m['slug']}/",
        m["name"],
        f"{m['name']}: {m['watts']} W{' on BLAKE2b' if m.get('watts_note') else ''}, one 6-pin 12V cable. {m['tagline']}",
        f"""<section class="wrap block">
  <p class="crumbs"><a href="/shop/">Shop</a> / {m['name']}</p>
  <div class="product">
    <div class="product-tile"><span>{m['short']}</span></div>
    <div>
      <h1>{m['name']}</h1>
      <p class="lede">{m['tagline']}</p>
      <p>Each {m['short']} is sold as its own unit, with its own photos, test results and price.</p>
      <p><a class="button" href="#{m['slug']}">See units for sale</a></p>
      <p class="fine">{m['condition']}. {psu_line(m)}.</p>
    </div>
  </div>
</section>

<section class="wrap block two-col">
  <div>
    <h2>Specifications</h2>
    <table class="specs">
      <tr><th scope="row">Power at the wall</th><td>{m.get('watts_note') or str(m['watts']) + ' W, give or take 5%'}</td></tr>
      <tr><th scope="row">Power input</th><td>One 6-pin (2x3) cable, 12V</td></tr>
      <tr><th scope="row">Noise</th><td>{m['noise']}</td></tr>
      <tr><th scope="row">Size</th><td>175 x 150 x 84 mm</td></tr>
      <tr><th scope="row">Weight</th><td>2 kg</td></tr>
      <tr><th scope="row">Network</th><td>Ethernet</td></tr>
      <tr><th scope="row">Condition</th><td>{m['condition']}</td></tr>
      {f"<tr><th scope='row'>Software</th><td>{m['software']}</td></tr><tr><th scope='row'>Managing it</th><td>{m['managing']}</td></tr>" if m.get('software') else ''}
    </table>
    <p class="fine">{"Power, noise, size and weight" if m['noise_is_stock'] else "Power, size and weight"} are the manufacturer's stock figures.</p>
  </div>
  <div id="psu">
    <h2>Power supply options</h2>
    <p>This machine needs a 12V supply with one 6-pin (2x3) plug. Goldshell's rule: 80% of the supply's rated watts must cover the machine, so one {m['short']} needs {m['min_psu']} W or more.{(' ' + m['psu_note']) if m.get('psu_note') else ''}</p>
    <ul class="psu">
      <li><h3>For one machine</h3><p>A 12V supply rated 300 W or more with a 6-pin plug.</p></li>
      <li><h3>For up to four machines</h3><p><a href="https://apextomining.com/product/goldshell-1200w-psu-power-supply/">Goldshell 1200W PSU</a>, made for the Box series. This listing states an input of 176 to 264 V, so check it suits your outlet before you buy.</p></li>
      <li><h3>For up to five machines</h3><p><a href="https://www.goldshell.com/product/goldshell-1500w-psu/">Goldshell 1500W PSU</a>. It has 1,200 W usable by the same rule, as long as your unit has five cables.</p></li>
    </ul>
    <p class="warn">Goldshell warns that ATX computer power supplies can shorten the life of the machine. Supplies rated 240 W are too small.</p>
    <p><a class="text-link" href="/guides/setup/">How to set up {'an' if m['short'].startswith('H') else 'a'} {m['short']}</a></p>
    <p><a class="text-link" href="/guides/power/">How to power your miners safely at home</a></p>
  </div>
</section>

<section class="band"><div class="wrap">
    {unit_row(m['slug'], heading=m['short'] + " units for sale")}
    {UNIT_ROWS_NOTE}
</div></section>

<section class="wrap block">
  <div class="callout">
    <div><h2>First machine?</h2><p>See what else you need before you order.</p></div>
    <a class="button quiet" href="/start/">Start here</a>
  </div>
</section>""",
        current="/shop/",
    )

# ---- One unit ----------------------------------------------------------------
page(
    "shop/unit/",
    "Unit",
    "Photos, test results and live XBT price for one machine.",
    """<section class="wrap block">
  <p class="crumbs"><a href="/shop/">Shop</a> / <span id="u-crumb">Unit</span></p>
  <p id="u-loading">Loading unit</p>
  <noscript><p class="alert">Unit pages need JavaScript turned on.</p></noscript>
  <div id="u-missing" hidden>
    <h1>Unit not available</h1>
    <p class="lede" id="u-missing-text"></p>
    <p><a class="button" href="/shop/">See units for sale</a></p>
  </div>
  <div class="product unit" id="u-root" hidden>
    <div class="gallery">
      <div class="gallery-main" id="u-main"></div>
      <ul class="gallery-thumbs" id="u-thumbs" aria-label="Photos of this unit"></ul>
    </div>
    <div>
      <span class="stock" id="u-badge"></span>
      <h1 id="u-title"></h1>
      <div class="product-price"><span class="live-price" id="u-price" aria-live="polite"></span>
        <span class="price-note">Live price, follows the market. Data: <a href="https://xbt.live">xbt.live</a></span></div>
      <p><a class="button disabled" id="u-buy" data-buy href="/shop/" aria-disabled="true">Loading</a></p>
      <p class="fine" id="u-reserved" hidden>Another buyer is paying for this unit right now. If their order is not paid in time, it becomes available again.</p>
      <p class="fine">Used and tested. Shipping is included in the price. The power supply is sold separately. All sales are final, see <a href="/shipping-returns/">shipping and returns</a>.</p>
      <h2>This unit</h2>
      <table class="specs" id="u-facts"></table>
      <p><a class="text-link" id="u-model-link" href="/shop/">Model specifications and power supply options</a></p>
    </div>
  </div>
</section>""",
    current="/shop/",
    scripts=("unit.js",),
    noindex=True,
)

# ---- Sell --------------------------------------------------------------------
sell_form = (
    f"""<h2 id="form">Tell us about your machine</h2>
  <div class="form-frame">
    <iframe src="{SELL_FORM_URL}?embedded=true" title="Sell your machine form" loading="lazy" style="--form-h: {SELL_FORM_HEIGHT}px">Loading the form</iframe>
  </div>
  <p class="fine">Form not showing? <a href="{SELL_FORM_URL}">Open it in a new tab</a>, or email {contact_html()}.</p>"""
    if SELL_FORM_URL
    else f"<p>The selling form is being set up. Until then, send the details below to {contact_html()}.</p>"
)
page(
    "sell/",
    "Sell your machine",
    "Sell your KD-Box or HS-Box miner to Bitcoin Hashrate Reserve and get paid in XBT.",
    f"""<section class="wrap block page-head narrow">
  <h1>Sell your machine</h1>
  <p class="lede">We buy Goldshell KD-Box and HS-Box miners and pay in XBT.</p>
  <p><a class="button" href="#form">Go to the form</a></p>
  <h2>What to have ready</h2>
  <ul class="plain">
    <li>The model: KD-Box or HS-Box.</li>
    <li>Whether it powers on and hashes today.</li>
    <li>Whether a power supply comes with it, and which one.</li>
    <li>Any damage, missing screws or noisy fans.</li>
    <li>Your asking price in XBT.</li>
    <li>Clear photos of the front, back and label.</li>
    <li>The country you would ship from.</li>
  </ul>
  <h2>How it works</h2>
  <ol class="plain">
    <li>You send the details.</li>
    <li>We reply with an offer in XBT, or a reason if we pass.</li>
    <li>If you accept, we agree shipping and payment terms in writing before anything moves.</li>
  </ol>
  {sell_form}
</section>""",
    current="/sell/",
    frames="https://docs.google.com",
)

# ---- Start here --------------------------------------------------------------
page(
    "start/",
    "Start here",
    "What you need to start mining Bitcoin on BLAKE2b at home.",
    '<section class="wrap block page-head guide-wide">\n' + guide_rows("""  <h1>Start here</h1>
  <p class="lede">Everything a first machine needs, in plain terms.</p>

  <h2>What you need</h2>
  <ul class="plain">
    <li><strong>A machine.</strong> A <a href="/shop/kd-box/">KD-Box</a> or an <a href="/shop/hs-box/">HS-Box</a>.</li>
    <li><strong>A power supply.</strong> Machines are sold without one. Each machine page lists the ones that fit.</li>
    <li><strong>A wall outlet.</strong> One machine draws about 130 to 205 W, less than a typical desktop computer.</li>
    <li><strong>An Ethernet cable and a free port on your router.</strong></li>
    <li><strong>An XBT address you control</strong>, so your earnings go straight to you. <a href="https://crossbillwallet.com">Crossbill Wallet</a> can give you one.</li>
    <li><strong>Somewhere to point it.</strong> That is your own node and gateway, or a pool that accepts direct connections. Step 8 of the <a href="/guides/setup/">setup guide</a> explains the difference, and why it affects whether you get paid.</li>
  </ul>

  <h2>Where to put it</h2>
  <ul class="plain">
    <li>Somewhere with moving air. All the power a machine draws comes back out as heat.</li>
    <li>Off the carpet and away from curtains, with the fan side clear.</li>
    <li>Noise differs by machine. The HS-Box is rated at 35 dB, about as loud as a quiet room fan. The KD-Box runs at roughly 50 to 55 dB, closer to a running dishwasher.</li>
  </ul>

  <h2>What to expect</h2>
  <ul class="plain">
    <li>Mining income changes every day with the network and the price. Nobody can promise a return.</li>
    <li>Your electricity bill goes up. Multiply the machine's watts by your power rate before you buy.</li>
    <li>A small machine earns through a pool in small pieces.</li>
    <li><strong>Mined coins are locked for about 180 days.</strong> This is a rule of the network for every block found since November 2026, planned to last until September 2027. The coins are yours, but you cannot spend them until the wait is over.</li>
  </ul>

  <p><a class="button" href="/shop/">Shop machines</a></p>
""") + "</section>",
    current="/start/",
)

# ---- Guides ------------------------------------------------------------------
# Each guide is a card on the Guides page. A guide with no "href" shows as coming soon.
GUIDES = [
    {
        "title": "Powering your miners safely",
        "href": "/guides/power/",
        "excerpt": "A miner runs at full power all day. How to keep your circuit, power strip and cords from overheating.",
        "tags": ["80% rule", "Circuits", "Extension cords", "120 V or 240 V"],
    },
    {
        "title": "Choosing a power supply",
        "links": [("/shop/kd-box/#psu", "KD-Box options"), ("/shop/hs-box/#psu", "HS-Box options")],
        "excerpt": "Which 12 V supplies fit a Box miner, how many machines one supply can run, and what to avoid.",
        "tags": ["PSU", "6-pin 12 V", "Sizing"],
    },
    {
        "title": "Setting up a KD-Box or HS-Box",
        "href": "/guides/setup/",
        "excerpt": "From unboxing to hashing in nine steps, with notes for each box where they differ.",
        "tags": ["KD-Box", "HS-Box", "Setup", "Pool"],
    },
]


def guide_card(g):
    tags = "".join(f"<li>{escape(t)}</li>" for t in g["tags"])
    if g.get("href"):
        title = f'<a href="{g["href"]}">{escape(g["title"])}</a>'
        action = f'<a class="button" href="{g["href"]}">Read guide</a>'
        badge = ""
    elif g.get("links"):
        title = escape(g["title"])
        action = '<p class="guide-links">' + " ".join(f'<a class="text-link" href="{h}">{escape(t)}</a>' for h, t in g["links"]) + "</p>"
        badge = ""
    else:
        title = escape(g["title"])
        action = ""
        badge = '<span class="stock soon">Being written</span>'
    return f"""<li class="card guide-card">
  <div class="card-body">
    {badge}
    <h2>{title}</h2>
    <p class="guide-excerpt">{escape(g["excerpt"])}</p>
    <ul class="tags" aria-label="Topics">{tags}</ul>
    {action}
  </div>
</li>"""


page(
    "guides/",
    "Guides",
    "Setup and safety guides for the machines sold at Bitcoin Hashrate Reserve.",
    f"""<section class="wrap block page-head">
  <h1>Guides</h1>
  <p class="lede">Short, practical guides written for a first-time miner.</p>
</section>
<section class="band"><div class="wrap">
  <ul class="grid guides">{"".join(guide_card(g) for g in GUIDES)}</ul>
  <p class="fine units-foot">New to all of this? <a href="/start/">Start here</a>.</p>
</div></section>""",
    current="/guides/",
)

WIRING = """<figure class="wiring">
  <svg viewBox="0 0 640 400" role="img" aria-labelledby="wiring-t">
    <title id="wiring-t">How a KD-Box or HS-Box connects: a wall outlet feeds the 12 volt power supply, which feeds the box through a 6-pin cable. An Ethernet cable joins the box to your router, and your laptop is on the same router.</title>
    <g fill="none" stroke-linecap="round">
      <path d="M150 88 V136" stroke="#55524E" stroke-width="4"/>
      <path d="M150 206 V240 Q150 262 172 262 H236 Q258 262 258 284 V308" stroke="#9B091C" stroke-width="8"/>
      <path d="M490 206 V240 Q490 262 468 262 H404 Q382 262 382 284 V308" stroke="#1C1B1A" stroke-width="5"/>
      <path d="M490 88 V136" stroke="#55524E" stroke-width="4" stroke-dasharray="2 10"/>
    </g>
    <g fill="#FFFFFF" stroke="#D9D6D1" stroke-width="2">
      <rect x="40" y="18" width="220" height="70" rx="8"/><rect x="40" y="136" width="220" height="70" rx="8"/>
      <rect x="380" y="18" width="220" height="70" rx="8"/><rect x="380" y="136" width="220" height="70" rx="8"/>
    </g>
    <rect x="200" y="308" width="240" height="78" rx="8" fill="#1C1B1A"/>
    <g font-family="Archivo, Arial, sans-serif" font-size="23" font-weight="700" text-anchor="middle" fill="#1C1B1A">
      <text x="150" y="61">Wall outlet</text><text x="150" y="179">Power supply</text>
      <text x="490" y="61">Your laptop</text><text x="490" y="179">Router</text>
      <text x="320" y="355" fill="#FFFFFF">Your miner</text>
    </g>
    <g font-family="Archivo, Arial, sans-serif" font-size="20" fill="#55524E">
      <text x="36" y="298">6-pin cable</text><text x="604" y="298" text-anchor="end">Ethernet cable</text>
    </g>
  </svg>
  <figcaption>Connect both cables while the power supply is switched off.</figcaption>
</figure>"""

page(
    "guides/setup/",
    "Setting up a KD-Box or HS-Box",
    "How to set up a Goldshell KD-Box or HS-Box to mine Bitcoin on BLAKE2b: inspection, power, network, mode and pool settings.",
    '<section class="wrap block page-head guide-wide">\n' + guide_rows(f"""  <p class="crumbs"><a href="/guides/">Guides</a> / Setting up a KD-Box or HS-Box</p>
  <h1>Setting up a <span class="nowrap">KD-Box</span> or <span class="nowrap">HS-Box</span></h1>
  <p class="lede">Both boxes plug in the same way. Their software is different, so steps 6 to 8 have a note for each one. Read it through once before you plug anything in.</p>

  <h2>How the two boxes differ</h2>
  <table class="compare">
    <tr><td></td><th scope="col">KD-Box</th><th scope="col">HS-Box</th></tr>
    <tr><th scope="row">Software</th><td>Converted to mine BLAKE2b</td><td>Goldshell's own</td></tr>
    <tr><th scope="row">We set it up with</th><td>Crossbill Mining Dashboard</td><td>Its own web page</td></tr>
    <tr><th scope="row">You can manage it with</th><td>The same, or any tool you prefer</td><td>Its own web page</td></tr>
    <tr><th scope="row">Mining mode</th><td>Already set</td><td>Set to blake2b(SC)</td></tr>
    <tr><th scope="row">Reset button</th><td>Do not use it</td><td>Safe to use</td></tr>
  </table>

  <h2>Have these ready</h2>
  <ul class="plain">
    <li><strong>A 12 V power supply</strong> with a free 6-pin cable. See which ones fit a <a href="/shop/kd-box/#psu">KD-Box</a> or an <a href="/shop/hs-box/#psu">HS-Box</a>.</li>
    <li><strong>An Ethernet cable</strong> and a free port on your router.</li>
    <li><strong>A laptop</strong> on the same home network. Turn off any VPN while you do this.</li>
    <li><strong>A new XBT address</strong> made for mining, from a wallet you control. Do not use an address that ever held coins on the older SHA-256 chain.</li>
    <li><strong>Somewhere to point the miner.</strong> That is your own gateway or a pool. Step 8 explains the choice, so read it first.</li>
    <li><strong>For a KD-Box: a way to manage it.</strong> See the note below.</li>
  </ul>
  <div class="unit-pair picture">
  <div class="unit-note">
    <h3>Managing a KD-Box is your choice</h3>
    <p>Every KD-Box we sell was converted and fully set up for BLAKE2b with our own Crossbill Mining Dashboard. It is free, and it runs on a StartOS server or your own computer, so this guide uses it for the examples.</p>
    <p>You do not have to use it. There are other tools and good guides from other miners online, and you can also run the <a href="https://gist.github.com/miningdegen/7c4dea0a4fb28be2a50e886328a581f0">conversion script by Mining Degen</a> yourself over SSH. If you go another way, follow that guide for steps 6 to 8.</p>
  </div>

  {WIRING}
  </div>

  <h2>1. Look it over</h2>
  <p>Take the miner out of the box and check it in good light. The fans should be clean enough to turn freely, and nothing inside should rattle. Look closely at the power connector on the back.</p>
  <p class="warn">If you see burn marks, melted plastic or bent pins, do not plug it in. Take photos and <a href="/contact/">email us</a>. See <a href="/shipping-returns/">shipping and returns</a> for how claims work.</p>

  <h2>2. Pick its spot</h2>
  <p>Place it on a hard surface with open space in front of and behind the fans. All the power it draws comes back out as heat, so it needs moving air. A KD-Box is the louder of the two, at roughly 50 to 55 dB.</p>

  <h2>3. Switch the power supply off</h2>
  <p>Turn the supply off and unplug it from the wall before you connect the miner. If the same supply already runs other miners, they have to go off too.</p>
  <p class="warn">Never plug a miner into a supply that is switched on. It can spark at the connector, trip the supply, and damage every miner attached to it.</p>

  <h2>4. Connect the cables</h2>
  <ol class="plain">
    <li>Plug the Ethernet cable into the miner and into your router.</li>
    <li>Plug the 6-pin power cable into the miner. It fits one way only, so do not force it.</li>
    <li>Give each connector a gentle tug. Nothing should be loose.</li>
  </ol>

  <h2>5. Power it on</h2>
  <p>Plug the supply back into the wall and switch it on. The fans start, and the small lights by the Ethernet port come on when the network connection works. Give it a few minutes to start up.</p>

  <h2>6. Find it on your network</h2>
  <div class="unit-note">
    <h3>KD-Box</h3>
    <ol class="plain">
      <li>Find the KD-Box in your router's list of devices and note its address, such as 192.168.1.87. Reserve that address in the router so it never changes.</li>
      <li>Open the tool you want to manage it with. To use Crossbill Mining Dashboard on StartOS, add the Crossbill registry, <code>https://start9.crossbillwallet.com</code>, and install it from there. On your own computer, follow the steps on <a href="https://github.com/crossbill-wallet/kdbox-dashboard">its GitHub page</a>.</li>
    </ol>
    <p>The miner's own Goldshell page may open for a minute and then freeze. That is normal on a converted KD-Box.</p>
  </div>
  <div class="unit-note">
    <h3>HS-Box</h3>
    <ol class="plain">
      <li>On your laptop, open <a href="https://find.goldshell.com">find.goldshell.com</a>. It lists the Goldshell miners on your home network, each with its own local address. Click the settings icon next to yours to open its page.</li>
      <li>Sign in at the top right. The factory password is <code>123456789</code>. Change it on the System page once you are in.</li>
    </ol>
  </div>

  <h2>7. Check that it mines BLAKE2b</h2>
  <div class="unit-note">
    <h3>KD-Box</h3>
    <p>Nothing to set. It was converted, set up and tested on BLAKE2b before we sold it.</p>
    <p><strong>Do not update its firmware, and do not hold its reset button.</strong> Either one could undo the conversion or lock you out of the miner.</p>
  </div>
  <div class="unit-note">
    <h3>HS-Box</h3>
    <p>An HS-Box has two mining modes. In the miner settings, choose <strong>blake2b(SC)</strong> and apply it. The other mode, HNS, mines a different coin, so it earns no XBT and draws more power. We test it in the right mode, but check it anyway, and check it again after any reset.</p>
  </div>

  <h2>8. Tell it where to mine</h2>
  <p>First decide what the miner connects to. This part is the same for both boxes.</p>
  <h3>Your own gateway</h3>
  <p>This is the way we do it, and the way the makers of Bitcoin Knots ask everyone to mine. You run a Bitcoin Knots node and a DATUM Gateway at home, on a StartOS server for example, and your miner connects to the gateway.</p>
  <h3>A pool, with no gateway</h3>
  <p>Without a node, you can connect the miner to a pool that accepts direct connections. The pool's own site gives the address and port.</p>
  <p class="warn">Read the pool's rules for direct connections first. At some pools they are donations and pay you nothing. The Bitcoin Knots 29.4.3 release notes also say that people who mine without their own gateway should not expect to be paid in the future. <a href="https://xbt.live/pools/">Compare pools on xbt.live</a>.</p>
  <h3>The details you need</h3>
  <table class="specs">
    <tr><th scope="row">Address</th><td>Your gateway's address at home, or the pool's address</td></tr>
    <tr><th scope="row">Port</th><td>The stratum port. For the Datum Gateway (BLAKE2b) Companion on StartOS it is <code>23336</code></td></tr>
    <tr><th scope="row">Worker or user</th><td>Your XBT address, a dot, and a name for this miner, with no spaces: <code>bc1q...xyz.box1</code></td></tr>
    <tr><th scope="row">Password</th><td><code>x</code></td></tr>
  </table>
  <p>Use the gateway's stratum port, not the port of its web page. They are easy to mix up.</p>
  <div class="unit-note">
    <h3>KD-Box</h3>
    <p><strong>With Crossbill Mining Dashboard:</strong> on StartOS, run its action called <strong>Convert a KD Box</strong>. On your own computer, run <code>python3 kdbox_dashboard.py convert</code>. Enter the miner's address, then the pool address, port and worker. Leave the passwords empty. Your KD-Box is already converted, so this changes only the pool and adds the miner to your dashboard.</p>
    <p><strong>With another tool:</strong> enter the same pool details there.</p>
    <p>Either way, the miner earns nothing for you until its pool is changed to yours.</p>
  </div>
  <div class="unit-note">
    <h3>HS-Box</h3>
    <p>On the miner's page, open the miner settings and add a pool. The address and port go in one box, like this: <code>stratum+tcp://192.168.1.50:23336</code>. Then enter the user and password, and save.</p>
  </div>

  <h2>9. Check that it is hashing</h2>
  <ol class="plain">
    <li>Look at the hashrate: in your dashboard for a KD-Box, on the miner's own page for an HS-Box. It climbs slowly. Give it an hour, then compare the average with the one listed for your unit.</li>
    <li>If you run a gateway, open its page. The number of connected miners should have gone up by one.</li>
    <li>Look up your address on the pool's site. The new hashrate shows there after a while, and your share starts to grow.</li>
    <li>For a KD-Box, watch the temperature for the first hour. It stops itself at 84 C to protect the chips.</li>
  </ol>

  <h2>When you can spend what you mine</h2>
  <p>Newly mined XBT is locked for 25,920 blocks, about 180 days, before it can be spent. It is a rule of the network for every block found since November 2026, at every pool, and it is planned to last until September 2027. The coins are yours from the day the block is found.</p>

  <h2>If something is not right</h2>
  <p>On either box:</p>
  <ul class="plain">
    <li><strong>It is not on the network.</strong> Check both ends of the Ethernet cable, make sure your laptop is on the same network with no VPN, and wait five minutes.</li>
    <li><strong>It is on but not hashing.</strong> Check the pool address, port and worker letter by letter.</li>
    <li><strong>It smells hot or the plug is discolored.</strong> Switch the supply off at once and leave it off.</li>
  </ul>
  <div class="unit-note">
    <h3>KD-Box</h3>
    <ul class="plain">
      <li><strong>It dropped off the dashboard after a power cut.</strong> Check whether your router gave it a new address. If the address is the same and you use Crossbill Mining Dashboard, run Convert a KD Box again with the same details, then switch the miner off and on.</li>
      <li><strong>It stopped itself.</strong> Your dashboard shows the reason. Check the fans and the airflow before you start it again.</li>
    </ul>
  </div>
  <div class="unit-note">
    <h3>HS-Box</h3>
    <ul class="plain">
      <li><strong>The password does not work.</strong> With the miner on, hold the reset button on the back for 5 to 10 seconds, until the lights flash. The password goes back to <code>123456789</code>. A reset also clears the pool settings, so repeat steps 7 and 8.</li>
      <li><strong>It hashes but earns nothing.</strong> Check that the mode is blake2b(SC).</li>
    </ul>
  </div>
  <p>Still stuck? <a href="/contact/">Email us</a> with your unit number and a photo of the screen. Cover up your wallet address first.</p>
  <p>Next: <a href="/guides/power/">Powering your miners safely</a>.</p>
""") + "</section>",
    current="/guides/",
)

page(
    "guides/power/",
    "Powering your miners safely",
    "How to plug in box miners safely at home: circuits, the 80% rule, power strips, extension cords and 120 V or 240 V supplies.",
    '<section class="wrap block page-head guide-wide">\n' + guide_rows("""  <p class="crumbs"><a href="/guides/">Guides</a> / Powering your miners safely</p>
  <h1>Powering your miners safely</h1>
  <p class="lede">A miner runs at full power all day, every day. Wiring that is fine for a lamp or a phone charger can overheat under that kind of load, so a few rules matter more than usual.</p>

  <h2>Miners count as a continuous load</h2>
  <p>US electrical code treats anything that draws its full power for three hours or more as a continuous load. A continuous load should use no more than 80% of the circuit breaker's rating.</p>
  <table class="specs">
    <tr><th scope="row">15 A breaker, 120 V</th><td>Up to 12 A, about 1,440 W</td></tr>
    <tr><th scope="row">20 A breaker, 120 V</th><td>Up to 16 A, about 1,920 W</td></tr>
    <tr><th scope="row">20 A breaker, 240 V</th><td>Up to 16 A, about 3,840 W</td></tr>
  </table>
  <p>That limit covers everything on the circuit, not only the miners. One circuit usually feeds several outlets, often in more than one room, so add up whatever else is plugged in on that breaker. A KD-Box draws about 205 W and an HS-Box about 130 W on BLAKE2b (230 W in HNS mode) at the wall, which is under 2 A each at 120 V.</p>

  <h2>Plug straight into the wall</h2>
  <ul class="plain">
    <li><strong>Never daisy chain.</strong> Do not plug a power strip into another power strip, or an extension cord into another extension cord. Every extra cord adds resistance, and resistance turns into heat.</li>
    <li><strong>Use one good power strip at most.</strong> Pick one rated for the total load, plugged directly into a wall outlet.</li>
    <li><strong>Avoid extension cords where you can.</strong> If you must use one, choose a heavy one rated above your load, and keep it as short as possible.</li>
    <li><strong>Never run a cord coiled.</strong> Unroll the whole cord. A coiled cord traps its own heat and can melt its insulation.</li>
    <li><strong>Keep cords uncovered.</strong> Do not run cords under rugs, carpet or furniture, where heat cannot escape.</li>
  </ul>

  <h2>120 V or 240 V</h2>
  <p>Most US wall outlets are 120 V. A single 12 V supply for one machine runs from a normal outlet. Some larger supplies made for several machines need 240 V, the kind of circuit a dryer or a range uses. Check the input voltage printed on any supply before you buy it, and have an electrician add a 240 V circuit if you need one.</p>

  <h2>Give it air and keep an eye on it</h2>
  <ul class="plain">
    <li>Leave space around the miner and its power supply so the fans can move air.</li>
    <li>Keep it away from paper, curtains and anything else that burns easily.</li>
    <li>For the first few days, touch the plugs and cords now and then. Warm is normal. Hot, discolored or smelling of plastic means unplug it and find out why.</li>
    <li>A breaker that trips is telling you the circuit is overloaded. Move a load to another circuit instead of resetting it again and again.</li>
  </ul>

  <p class="warn">This is general guidance, not electrical advice for your home. If you are unsure what a circuit can carry, ask a licensed electrician.</p>
  <p>Power supply options for each machine are on the <a href="/shop/kd-box/">KD-Box</a> and <a href="/shop/hs-box/">HS-Box</a> pages.</p>
""") + "</section>",
    current="/guides/",
)

# ---- FAQ ---------------------------------------------------------------------
page(
    "faq/",
    "FAQ",
    "Common questions about buying from Bitcoin Hashrate Reserve.",
    '<section class="wrap block page-head guide-wide faq">\n' + guide_rows(f"""  <h1>Questions and answers</h1>
  <h2>How do I pay?</h2>
  <p>In XBT only. There are no cards, bank transfers or other coins.</p>
  <h2>Why does the price change?</h2>
  <p>Each machine has a steady value, and the page shows what that is worth in XBT right now. When the XBT market price moves, the XBT amount moves with it. The price data comes from <a href="https://xbt.live">xbt.live</a>.</p>
  <h2>Can I buy two machines at once?</h2>
  <p>Yes, up to two in one order. Open one machine, click Buy, then add the second at checkout. You make one payment, and both go to the same address.</p>
  <h2>How long is my price held?</h2>
  <p>When you place an order, your XBT price is locked for a short time, shown as a countdown on your order page. Once your payment is seen on the network, the clock stops.</p>
  <h2>My payment is taking a long time. Is that a problem?</h2>
  <p>No. A payment sent with a very low network fee can take a while to confirm. Your price stays locked from the moment the payment is first seen, and your order page updates by itself.</p>
{OPENING_FAQ}  <h2>Do machines come with a power supply?</h2>
  <p>No. Only the machine is sold. The <a href="/shop/kd-box/#psu">KD-Box</a> and <a href="/shop/hs-box/#psu">HS-Box</a> pages list the supplies that fit.</p>
  <h2>What do these machines mine?</h2>
  <p>Bitcoin on BLAKE2b. That is the only chain this shop serves.</p>
  <h2>When can I spend what I mine?</h2>
  <p>About 180 days after each block is found. The network holds newly mined coins for that long until September 2027. See <a href="/start/">what to expect</a>.</p>
{SELL_FAQ}  <h2>How do I reach you?</h2>
  <p>Through {contact_html()}.</p>
""") + "</section>",
    current="/faq/",
)

# ---- Checkout ----------------------------------------------------------------
page(
    "checkout/",
    "Checkout",
    "Order a mining machine.",
    """<section class="wrap block page-head narrow">
  <h1>Checkout</h1>
  <p class="lede">Tell us where to ship it. You will get your payment details on the next step.</p>
  <noscript><p class="alert">Ordering needs JavaScript turned on.</p></noscript>
  <p class="alert" id="co-closed" hidden></p>
  <form id="co-form" class="form" novalidate>
    <p class="alert" id="co-changed" role="alert" hidden></p>
    <div class="summary" aria-live="polite">
      <p class="summary-item" id="co-item">Loading your unit</p>
      <dl class="co-lines" id="co-lines"></dl>
      <p id="co-summary"></p>
    </div>
    <div class="field" id="co-second-field" hidden><label for="co-second">Add a second machine?</label><select id="co-second" name="second" autocomplete="off"></select>
      <p class="hint" id="co-offer" hidden></p></div>

    <h2>Ship to</h2>
    <div class="field"><label for="co-name">Full name</label><input id="co-name" name="name" autocomplete="name" maxlength="100" required></div>
    <div class="field"><label for="co-line1">Street address</label><input id="co-line1" name="line1" autocomplete="address-line1" maxlength="120" required></div>
    <div class="field"><label for="co-line2">Apartment, suite, unit (optional)</label><input id="co-line2" name="line2" autocomplete="address-line2" maxlength="120"></div>
    <div class="field-row">
      <div class="field"><label for="co-city">City</label><input id="co-city" name="city" autocomplete="address-level2" maxlength="80" required></div>
      <div class="field"><label for="co-region">State</label><input id="co-region" name="region" autocomplete="address-level1" maxlength="80"></div>
      <div class="field"><label for="co-postal">ZIP code</label><input id="co-postal" name="postal" autocomplete="postal-code" maxlength="20" required></div>
    </div>
    <div class="field"><label for="co-country">Country</label><select id="co-country" name="country" autocomplete="country"></select></div>

    <h2>Contact</h2>
    <div class="field"><label for="co-email">Email</label><input id="co-email" name="email" type="email" autocomplete="email" maxlength="254" required>
      <p class="hint">We send your payment details, your receipt and your tracking number here.</p></div>
    <div class="field"><label for="co-refund">XBT refund address (optional)</label><input id="co-refund" name="refund_address" autocomplete="off" maxlength="100">
      <p class="hint">Where to return your coins if we ever have to cancel the order.</p></div>
    <div class="field trap" aria-hidden="true"><label for="co-website">Leave this empty</label><input id="co-website" name="website" tabindex="-1" autocomplete="off"></div>

    <p class="alert" id="co-error" role="alert" hidden></p>
    <p><button class="button" id="co-submit" type="submit" disabled>Continue to payment</button></p>
    <p class="fine">Payment is in XBT only. Your price locks when you continue. By ordering you accept the <a href="/terms/">terms</a>, and your details are handled as described on the <a href="/privacy/">privacy page</a>.</p>
  </form>
</section>""",
    scripts=("checkout.js",),
    noindex=True,
)

# ---- Order status ------------------------------------------------------------
page(
    "order/",
    "Your order",
    "Payment details and status for your order.",
    f"""<section class="wrap block page-head narrow" id="order" data-contact="{CONTACT_EMAIL}">
  <h1 id="od-title">Your order</h1>
  <noscript><p class="alert">This page needs JavaScript turned on.</p></noscript>
  <p class="lede" id="od-lede">Loading your order.</p>

  <div id="od-pay" hidden>
    <div class="pay-box">
      <div class="pay-main">
        <p class="pay-label">Send exactly</p>
        <p class="pay-amount"><span id="od-amount"></span> XBT <button class="copy" type="button" data-copy="od-amount">Copy</button></p>
        <p class="pay-label">To this address</p>
        <p class="pay-address"><span id="od-address"></span> <button class="copy" type="button" data-copy="od-address">Copy</button></p>
        <p class="pay-timer" id="od-timer"></p>
      </div>
      <div class="pay-qr" id="od-qr" role="img" aria-label="QR code of the payment address"></div>
    </div>
    <ul class="plain">
      <li>Send XBT only. That is Bitcoin on the BLAKE2b chain.</li>
      <li>Send the full amount in one payment.</li>
      <li>The QR code holds the address only. Enter the amount yourself.</li>
      <li>A very low network fee can delay your order. Your price stays locked once the payment is seen.</li>
    </ul>
  </div>

  <ol class="track" id="od-track" hidden>
    <li data-step="waiting">Waiting for payment</li>
    <li data-step="seen">Payment seen</li>
    <li data-step="paid">Paid</li>
    <li data-step="shipped">Shipped</li>
  </ol>

  <p id="od-again" hidden><a class="button" href="/shop/">Start a new order</a></p>

  <dl class="od-facts" id="od-facts" hidden>
    <div><dt id="od-item-label">Item</dt><dd id="od-item"></dd></div>
    <div id="od-discount-row" hidden><dt>Discount</dt><dd id="od-discount"></dd></div>
    <div><dt>Amount</dt><dd><span id="od-amount2"></span> XBT</dd></div>
    <div id="od-conf-row"><dt>Confirmations</dt><dd id="od-conf"></dd></div>
    <div id="od-track-row" hidden><dt>Tracking</dt><dd id="od-tracking"></dd></div>
  </dl>
  <p class="fine" id="od-foot" hidden>This page updates by itself. Keep its link private: it is the only way back to this order.</p>
</section>""",
    scripts=("vendor/qrcode.js", "order.js"),
    noindex=True,
    referrer="no-referrer",
)

# ---- Policy and contact pages ------------------------------------------------
page(
    "shipping-returns/",
    "Shipping and returns",
    "Shipping, returns and how machines are tested at Bitcoin Hashrate Reserve.",
    '<section class="wrap block page-head guide-wide">\n' + guide_rows(f"""  <h1>Shipping and returns</h1>
  <p class="lede">Orders ship within 3 business days of payment. All sales are final.</p>

  <h2>Shipping</h2>
  <ul class="plain">
    <li>Your order ships within 3 business days after your payment is confirmed on the network.</li>
    <li>Shipping is included in the price. There is no separate shipping charge.</li>
    <li>We ship within the United States only.</li>
    <li>Two machines in one order go to the same address. They may arrive in separate boxes, each with its own tracking number.</li>
    <li>You get an email with your tracking number when your order ships, and it also appears on your order page.</li>
    <li>Only the box miner is sold. A power supply is never included. Each machine page lists the power supplies that fit it.</li>
  </ul>

  <h2>How machines are tested</h2>
  <ul class="plain">
    <li>A machine is listed for sale only after it has hashed on BLAKE2b for at least 7 days.</li>
    <li>That test period is how we measure each unit's average hashrate and hardware errors, which are shown on its page.</li>
    <li>Every machine is verified working again before it ships.</li>
  </ul>

  <h2>Returns</h2>
  <p>Returns are not accepted for any unit. All sales are final.</p>

  <h2>If your machine arrives dead or damaged</h2>
  <ul class="plain">
    <li>Email {contact_html()} within 7 days of delivery.</li>
    <li>Include your order link and clear photos of the machine and the packaging.</li>
    <li>Because each machine is verified working before it ships, we review every case individually and decide on a replacement or a refund case by case.</li>
    <li>Refunds, when granted, are sent in XBT.</li>
  </ul>
""") + "</section>",
)

page(
    "contact/",
    "Contact",
    "How to contact Bitcoin Hashrate Reserve.",
    f"""<section class="wrap block page-head narrow">
  <h1>Contact</h1>
  <p class="lede">You can reach the shop through {contact_html()}.</p>
{SELL_CONTACT}</section>""",
)

page(
    "terms/",
    "Terms",
    "Terms of sale at Bitcoin Hashrate Reserve.",
    '<section class="wrap block page-head guide-wide">\n' + guide_rows(f"""  <h1>Terms of sale</h1>
  <p class="lede">These terms apply to every order placed at hashrate-reserve.shop.</p>

  <h2>What is sold</h2>
  <ul class="plain">
    <li>Used mining machines. Each unit is listed with its own measured details, such as average hashrate and hardware errors.</li>
    <li>Only the box miner is sold. A power supply is never included.</li>
    <li>Machines are sold as they are described on their unit page, with no warranty beyond what is written on the <a href="/shipping-returns/">Shipping and returns</a> page.</li>
  </ul>

  <h2>Price and payment</h2>
  <ul class="plain">
    <li>Payment is in XBT only, which is Bitcoin on the BLAKE2b chain.</li>
    <li>The price shown on the site follows the market. The exact XBT amount for your order is fixed when you place it and is held for the time shown on your order page.</li>
    <li>An order can hold one or two machines, paid for in one payment.</li>
    <li>When we run an offer, it applies to orders that meet its conditions and are placed before it ends. The discount is shown at checkout before you order.</li>
    <li>Once your payment is seen on the network, your price stays locked even if confirmation takes a while.</li>
    <li>Your order is paid when your payment has the number of network confirmations shown on your order page.</li>
    <li>Payments on the network cannot be reversed. Send only XBT, to the exact address on your order page.</li>
  </ul>

  <h2>Payments that do not match</h2>
  <ul class="plain">
    <li>If you send less than the amount due, send more than the amount due, or pay after your price hold has ended, we will contact you by email to sort it out.</li>
    <li>If a unit is no longer available when a late payment arrives, your payment is refunded.</li>
  </ul>

  <h2>Shipping, returns and refunds</h2>
  <ul class="plain">
    <li>All sales are final and returns are not accepted. The full policy is on the <a href="/shipping-returns/">Shipping and returns</a> page.</li>
    <li>Refunds, when granted, are sent in XBT, to the refund address you gave at checkout or one you confirm by email.</li>
    <li>If one machine in a discounted order is refunded, the refund is based on what you paid for that machine after the discount.</li>
    <li>We may cancel and refund an order if we cannot fulfil it.</li>
  </ul>

  <h2>Using your machine</h2>
  <ul class="plain">
    <li>Mining income changes with the network and the market. No return or earning is promised.</li>
    <li>You are responsible for powering and running your machine safely, including using a suitable power supply and outlet.</li>
  </ul>

  <h2>Your details</h2>
  <p>How your order details are handled is described on the <a href="/privacy/">Privacy</a> page.</p>

  <h2>Questions</h2>
  <p>Email {contact_html()}.</p>
""") + "</section>",
)

page(
    "privacy/",
    "Privacy",
    "What this website does and does not collect.",
    """<section class="wrap block page-head narrow">
  <h1>Privacy</h1>
  <p class="lede">This website sets no cookies and uses no outside trackers or analytics companies.</p>
  <ul class="plain">
    <li>The pages, fonts and images all load from this site.</li>
    <li>To show live prices and stock, your browser asks this shop's own payment service at pay.hashrate-reserve.shop. No other site is contacted.</li>
    <li>When you place an order, we keep your name, shipping address and email so we can ship it and email you about it. They are deleted 30 days after your order ships, or 7 days after an order ends without being completed.</li>
    <li>If you come through a link that carries an offer, your browser remembers the offer until it ends, so it still applies when you come back. If you use it, your order records which offer it was.</li>
    <li>Your order page link is private. Anyone who has the link can see that order's status, but never your name or address.</li>
""" + SELL_PRIVACY + """    <li>The site is hosted on GitHub Pages. GitHub may log visitor IP addresses, as any web host does.</li>
  </ul>

  <h2 id="counting">How we count visits</h2>
  <p>We count page visits, clicks and checkout steps ourselves, on our own server, to see which pages help people.</p>
  <ul class="plain">
    <li>Each count holds the page, the hour, what was clicked, the site that linked you here, whether you are on a phone or a computer, and a random number for that visit.</li>
    <li>It never holds your name, your IP address or anything you type. Order pages are not counted.</li>
    <li>The random number stays in the browser tab you are using. It is replaced after 30 minutes without activity and gone when you close the tab.</li>
    <li>If you place an order, it is tied to that random number until it is paid or ends, so we can count finished orders. Then the tie is deleted.</li>
    <li>Counts are deleted after 13 months. They are never sold or shared.</li>
  </ul>
  <p id="count-state" role="status"></p>
  <p><button class="button quiet" id="count-toggle" type="button" hidden>Do not count my visits</button></p>
</section>""",
)

# ---- Page not found ----------------------------------------------------------
# GitHub Pages shows 404.html for any address that does not exist.
page(
    "",
    "Page not found",
    "This page does not exist.",
    """<section class="wrap block page-head narrow">
  <h1>Page not found</h1>
  <p class="lede">There is nothing at this address. The link may be mistyped, or the page may have moved.</p>
  <p><a class="button" href="/shop/">Shop machines</a></p>
  <ul class="plain">
    <li><a href="/">Homepage</a></li>
    <li><a href="/guides/">Guides</a></li>
    <li><a href="/contact/">Contact</a></li>
  </ul>
  <p>Looking for an order? Open the link in your order email. It is the only way back to your order page.</p>
</section>""",
    noindex=True,
    file="404.html",
)

# ---- For search engines ------------------------------------------------------
urls = "".join(f"  <url><loc>https://{DOMAIN}/{p}</loc></url>\n" for p in PAGES)
(ROOT / "sitemap.xml").write_text(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + "</urlset>\n", encoding="utf-8")
(ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: https://{DOMAIN}/sitemap.xml\n", encoding="utf-8")

print("Built", len(list(ROOT.glob("**/index.html"))), "pages")
