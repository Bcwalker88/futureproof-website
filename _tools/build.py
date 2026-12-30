#!/usr/bin/env python3
"""Keep the shared parts of every page in sync.   Run from anywhere:  python3 _tools/build.py
                                                   Check only (CI):  python3 _tools/build.py --check

The site stays plain static HTML (GitHub Pages serves the files as-is). Edit the shared
pieces ONCE in _partials/ and run this script; it rewrites the marked blocks in every page:

  <!-- fp:gtag:start -->   ... _partials/gtag.html   (GA4 tag, analytics.js)
  <!-- fp:header:start --> ... _partials/header.html (skip link, logo, nav; aria-current per page)
  <!-- fp:footer:start --> ... _partials/footer.html (NAP, service + service-area links)

It also tags <body> with GA4 page context (data-page-type/-service/-suburb), normalises structured data (single LocalBusiness entity, no unverified ratings,
no empty offers), adds width/height + WebP <picture> sources to images/ photos, and keeps
<main id="main-content"> for the skip link. No third-party dependencies (stdlib only).

Business facts used in structured data live in BUSINESS below - change them here only.
"""
import datetime, glob, html, json, os, re, struct, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://futureproofantenna.com.au/"

# ---- Genuine business details (only facts already published on the site / confirmed by owner) ----
# Google Business Profile URL (e.g. https://maps.app.goo.gl/... or https://g.page/r/...). Empty = nothing shown.
# When set, the next build adds a "Read our Google reviews" link to every footer (GA4 event gbp_link_click) and the
# profile to the LocalBusiness "sameAs" structured data. Steps: _docs/GA4-ENQUIRY-TRACKING.md section 6.
GBP_URL = "https://www.google.com/maps/place/Future+Proof+Antenna+and+Cabling/@-31.7853155,116.0937433,10z/data=!4m8!3m7!1s0x2b3bba41448664b1:0x37b36f3abed71dd7!8m2!3d-31.7853155!4d116.0937433!9m1!1b1!16s%2Fg%2F11ymsntrs_"
BUSINESS = {
    "@context": "https://schema.org",
    "@type": "LocalBusiness",
    "@id": SITE + "#business",
    "name": "Future Proof Antenna & Cabling Services",
    "url": SITE,
    "logo": SITE + "images/future-proof-logo.png",
    "telephone": "+61 493 819 163",
    "address": {"@type": "PostalAddress", "addressLocality": "Alkimos", "addressRegion": "WA", "addressCountry": "AU"},
    "areaServed": [{"@type": "Place", "name": n + ", WA"} for n in (
        "Alkimos", "Butler", "Clarkson", "Eglinton", "Jindalee", "Joondalup", "Mindarie",
        "Quinns Rocks", "Ridgewood", "Two Rocks", "Wanneroo", "Yanchep")] + [{"@type": "Place", "name": "Perth northern suburbs, WA"}],
    "priceRange": "$$",
    "sameAs": ["https://www.facebook.com/futureproofantenna"] + ([GBP_URL] if GBP_URL else []),
}
PROVIDER_REF = {"@type": "LocalBusiness", "@id": BUSINESS["@id"], "name": BUSINESS["name"], "telephone": BUSINESS["telephone"]}
# Confirmed starting prices that may appear in structured data (owner-confirmed 2026-11-26).
SERVICE_MIN_PRICE = {"antenna": 299, "starlink": 399}

# Suburb landing pages: service prefix -> (display name, parent page); suburb -> nearby served suburbs
# (only suburbs already listed in BUSINESS["areaServed"]).
SUBURB_SERVICES = {
    "antenna-installation": ("TV antenna installation", "antenna.html", "Antenna"),
    "starlink-installation": ("Starlink installation", "starlink.html", "Starlink"),
    "wifi-installation": ("Wi-Fi installation", "homewifi.html", "Wi-Fi"),
    "nbn-relocation": ("NBN relocation", "nbn.html", "NBN"),
    "data-cabling": ("Data cabling", "datait.html", "Data cabling"),
    "tv-wall-mounting": ("TV wall mounting", "tvmount.html", "TV mounting"),
}
SUBURBS = {
    "butler": ("Butler", "Alkimos, Jindalee, Ridgewood, Clarkson and Quinns Rocks"),
    "joondalup": ("Joondalup", "Wanneroo and the surrounding suburbs across Perth’s north"),
    "yanchep": ("Yanchep", "Two Rocks, Eglinton and Alkimos"),
}


def suburb_of(page):
    m = re.match(r"^(%s)-(%s)\.html$" % ("|".join(SUBURB_SERVICES), "|".join(SUBURBS)), page)
    return (m.group(1), m.group(2)) if m else None


SUBURB_LOCAL_NOTES = {
    "butler": {
        "antenna-installation": "Homes around Butler’s coastal estates along Marmion Avenue and Lukin Drive face salt-laden sea breezes and modern Colorbond roofs, so corrosion-resistant mounts and metered signal checks help prevent dropouts.",
        "starlink-installation": "For single and double-storey brick and Colorbond homes across Butler, Jindalee and Ridgewood, we plan clean roof-mount placements with concealed cable paths away from eaves and solar arrays.",
        "wifi-installation": "Double-brick walls and larger family floorplans in Butler estates often cause Wi-Fi dead zones between the garage NBN point and living areas; hardwired access points keep coverage steady room to room.",
        "nbn-relocation": "Many Butler estates have the NBN box installed inside the garage where router signal struggles to reach bedrooms and studies. Relocating the NTD or adding a Cat6 link improves reliability.",
        "data-cabling": "We install ACMA-compliant Cat6 and Cat6a wall points across Butler homes for home offices, gaming setups, smart TVs and security camera runs.",
        "tv-wall-mounting": "Whether mounting onto plasterboard over brick or stud frames in Butler living rooms and alfresco spaces, we match the bracket and fasteners to the wall construction and keep cables tidy.",
    },
    "joondalup": {
        "antenna-installation": "Established homes around Lake Joondalup and the Wanneroo corridor often deal with ageing masts, splitters or tree-canopy signal shadows; we meter-test existing cabling before recommending replacement.",
        "starlink-installation": "Mature trees and multi-storey rooflines around Joondalup can obstruct Starlink line-of-sight. We check sky clearance on site and select a roof or pole mount that keeps cables neat.",
        "wifi-installation": "Multi-storey homes and brick renovations around Joondalup benefit from ceiling-mounted access points wired back to your router so upstairs bedrooms and home offices stay fast.",
        "nbn-relocation": "In established Joondalup and Wanneroo properties, relocating an awkward NBN wall socket or repairing weathered lead-in conduit can resolve dropouts and simplify modem placement.",
        "data-cabling": "We run structured Cat6/Cat6a cabling for Joondalup home offices, small business suites and multi-room residential networks, tested to ACMA standards.",
        "tv-wall-mounting": "From older double-brick living rooms to modern renovations in Joondalup, we handle masonry anchoring, recessed cable management and soundbar mounting.",
    },
    "yanchep": {
        "antenna-installation": "Outer northern coastal suburbs like Yanchep, Two Rocks and Eglinton sit further from Perth broadcast towers and face stronger coastal winds and salt spray, making marine-grade hardware and accurate meter alignment essential.",
        "starlink-installation": "Larger coastal blocks and outer-metro locations around Yanchep and Two Rocks are well suited to Starlink; we use wind-rated roof mounts and weather-sealed cable entries built for WA coastal weather.",
        "wifi-installation": "Sprawling coastal homes, granny flats and sheds around Yanchep and Eglinton often need hardwired access points or point-to-point links to extend reliable Wi-Fi beyond the main router.",
        "nbn-relocation": "For Yanchep and Eglinton properties with NBN boxes tucked in garages or front rooms, we relocate connections cleanly and inspect lead-in pathways for coastal wear.",
        "data-cabling": "We install Cat6 and Cat6a data points across Yanchep, Eglinton and Two Rocks for reliable remote work, streaming and PoE security camera cabling.",
        "tv-wall-mounting": "We wall-mount TVs cleanly in Yanchep homes and sheltered coastal alfresco areas, using appropriate anchors and concealed cabling.",
    },
}

SERVICE_GUIDE_LINKS = {
    "antenna-installation": ("blog-tv-antenna-reception-perth-coastal-suburbs.html", "TV Reception Problems in Perth’s Coastal Suburbs"),
    "starlink-installation": ("blog-starlink-roof-installation-perth.html", "Starlink Roof Installation in Perth"),
    "wifi-installation": ("blog-whole-home-wifi-wifi-7.html", "Whole-Home Wi-Fi &amp; Wi-Fi 7 Upgrades"),
    "nbn-relocation": ("blog-nbn-connection-relocation-perth.html", "NBN Connection &amp; Box Relocation in Perth"),
    "data-cabling": ("blog-cat6-cat6a-data-cabling.html", "Cat6 &amp; Cat6a Data Cabling Guide"),
    "tv-wall-mounting": ("blog-tv-wall-mounting-perth.html", "TV Wall Mounting Perth: Brackets &amp; Cables"),
}


def area_links(page):
    svc, sub = suburb_of(page)
    name, parent, _ = SUBURB_SERVICES[svc]
    town, nearby = SUBURBS[sub]
    others = [s for s in SUBURBS if s != sub]
    local_note = SUBURB_LOCAL_NOTES.get(sub, {}).get(svc, "")
    guide_href, guide_title = SERVICE_GUIDE_LINKS[svc]
    # lowercase only generic nouns ("Data cabling"); keep TV, Starlink, Wi-Fi, NBN as written
    lower = name[0].lower() + name[1:] if name.split()[0] in ("Data",) else name
    items = [f'<li><a href="{parent}">{name} across Perth’s northern suburbs</a></li>']
    items += [f'<li><a href="alkimos.html">Local services from our Alkimos home base</a></li>']
    items += [f'<li><a href="{svc}-{o}.html">{name} in {SUBURBS[o][0]}</a></li>' for o in others]
    items += [f'<li><a href="{guide_href}">Read our guide: {guide_title}</a></li>']
    more = " · ".join(f'<a href="{s}-{sub}.html">{SUBURB_SERVICES[s][2]}</a>' for s in SUBURB_SERVICES if s != svc)
    note_p = f'        <p>{local_note}</p>\n' if local_note else ""
    return (f'<section class="area-links" aria-labelledby="area-links-heading">\n'
            f'      <div class="section-inner">\n'
            f'        <h2 id="area-links-heading">{name} in {town} and nearby suburbs</h2>\n'
            f'        <p>Based in Alkimos, we provide {lower} in {town} and nearby {nearby}. '
            f'Same-day and next-day appointments may be available, subject to technician availability and location.</p>\n'
            f'{note_p}'
            f'        <ul class="area-links-list">\n          ' + "\n          ".join(items) + "\n        </ul>\n"
            f'        <p class="area-links-more">Other services in {town}: {more}</p>\n'
            f'      </div>\n    </section>')

# GA4 page context (analytics.js reads these <body> attributes and sends them with click_to_call, form_start and
# generate_lead). Values are fixed labels derived from the page file name only - never from anything a visitor types.
ANALYTICS_SERVICE = {"antenna": "antenna", "starlink": "starlink", "homewifi": "wifi", "nbn": "nbn",
                     "datait": "data_cabling", "tvmount": "tv_mounting"}
BLOG_SERVICE = {"blog-cat6-cat6a-data-cabling.html": "data_cabling", "blog-cctv-home-security-installation-perth.html": "cctv",
                "blog-nbn-connection-relocation-perth.html": "nbn", "blog-starlink-roof-installation-perth.html": "starlink",
                "blog-tv-antenna-reception-perth-coastal-suburbs.html": "antenna", "blog-tv-wall-mounting-perth.html": "tv_mounting",
                "blog-whole-home-wifi-wifi-7.html": "wifi"}
PAGE_TYPE = {"index.html": "home", "about.html": "about", "blog.html": "blog_index", "quote.html": "quote",
             "thankyou.html": "thank_you", "404.html": "not_found", "privacy.html": "privacy", "alkimos.html": "suburb"}


def analytics_context(page):
    """(page_type, page_service, page_suburb) for GA4 - see analytics.js."""
    sec = section_of(page)
    if suburb_of(page):
        svc, sub = suburb_of(page)
        return "suburb", ANALYTICS_SERVICE[sec], sub
    if page in BLOG_SERVICE: return "blog_post", BLOG_SERVICE[page], "none"
    if sec in ANALYTICS_SERVICE: return "service", ANALYTICS_SERVICE[sec], "none"
    return PAGE_TYPE.get(page, "other"), "general", "none"


def tag_body(t, page):
    ptype, svc, sub = analytics_context(page)
    def rep(m):
        attrs = re.sub(r'\sdata-page-(?:type|service|suburb)="[^"]*"', "", m.group(1))
        return f'<body{attrs} data-page-type="{ptype}" data-page-service="{svc}" data-page-suburb="{sub}">'
    return re.sub(r"<body((?:\s[^>]*)?)>", rep, t, count=1)


# Which nav item is "current" for each page (exact page -> aria-current="page", section -> "true").
SECTION = {"index.html": "home", "about.html": "about", "blog.html": "blog", "blog": "blog", "quote.html": "quote",
           "antenna": "antenna", "starlink": "starlink", "homewifi": "homewifi", "wifi-installation": "homewifi",
           "nbn": "nbn", "datait": "datait", "data-cabling": "datait", "tvmount": "tvmount", "tv-wall-mounting": "tvmount"}
SECTION_HOME = {"home": "index.html", "about": "about.html", "blog": "blog.html", "quote": "quote.html",
                "antenna": "antenna.html", "starlink": "starlink.html", "homewifi": "homewifi.html",
                "nbn": "nbn.html", "datait": "datait.html", "tvmount": "tvmount.html"}
SKIP_PAGES = re.compile(r"(DESKTOP-|^googl.*\.html$|^wifi\.html$)")  # wifi.html = legacy redirect stub


def section_of(page):
    if page in SECTION: return SECTION[page]
    for prefix, key in sorted(SECTION.items(), key=lambda kv: -len(kv[0])):
        if not prefix.endswith(".html") and (page == prefix + ".html" or page.startswith(prefix + "-")):
            return key
    return None


def read(p): return open(p, encoding="utf-8").read()
def partial(name): return read(os.path.join(ROOT, "_partials", name + ".html")).rstrip("\n")


def block(name, body):
    src = f"_partials/{name}.html" if os.path.exists(os.path.join(ROOT, "_partials", name + ".html")) else "area_links() in _tools/build.py"
    return (f"<!-- fp:{name}:start (generated from {src} by _tools/build.py - edit the source, not this block) -->\n"
            f"  {body}\n  <!-- fp:{name}:end -->")


def put_block(t, name, body, adopt_pattern=None, insert_before=None):
    """Replace an existing marked block; else replace the first adopt_pattern match; else insert."""
    mk = re.compile(rf"<!-- fp:{name}:start.*?<!-- fp:{name}:end -->", re.S)
    new = block(name, body)
    if mk.search(t): return mk.sub(lambda m: new, t, count=1)
    if adopt_pattern:
        m = re.search(adopt_pattern, t, re.S)
        if m: return t[:m.start()] + new + t[m.end():]
    if insert_before and insert_before in t:
        return t.replace(insert_before, new + "\n  " + insert_before, 1)
    raise SystemExit(f"cannot place block {name}")


# ---------- image dimensions (stdlib only) ----------
def img_size(path):
    with open(path, "rb") as f: d = f.read(65536)
    if d[:8] == b"\x89PNG\r\n\x1a\n": return struct.unpack(">II", d[16:24])
    if d[:4] == b"RIFF" and d[8:12] == b"WEBP":
        c = d[12:16]
        if c == b"VP8 ": w, h = struct.unpack("<HH", d[26:30]); return w & 0x3FFF, h & 0x3FFF
        if c == b"VP8L": b = d[21:25]; v = int.from_bytes(b, "little"); return (v & 0x3FFF) + 1, ((v >> 14) & 0x3FFF) + 1
        if c == b"VP8X": return int.from_bytes(d[24:27], "little") + 1, int.from_bytes(d[27:30], "little") + 1
    if d[:2] == b"\xff\xd8":
        with open(path, "rb") as f: d = f.read()
        i = 2
        while i < len(d):
            if d[i] != 0xFF: i += 1; continue
            m = d[i + 1]
            if m in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                h, w = struct.unpack(">HH", d[i + 5:i + 9]); return w, h
            if m in (0xD8, 0x01) or 0xD0 <= m <= 0xD7: i += 2; continue
            i += 2 + struct.unpack(">H", d[i + 2:i + 4])[0]
    raise ValueError("unknown image " + path)


def url(p): return p.replace(" ", "%20")


PHOTO_SIZES = "(max-width: 600px) 92vw, 480px"


def picture_for(m):
    """Rewrite one <img ... src="images/x.jpg"...> into <picture> with WebP sources + intrinsic size."""
    tag = m.group(0)
    if "data-fp-img" in tag: return tag
    src = re.search(r'src="(images/[^"]+)"', tag)
    if not src: return tag
    src = html.unescape(src.group(1)).replace("%20", " ")
    fs = os.path.join(ROOT, src)
    if not os.path.exists(fs): return tag
    stem, ext = os.path.splitext(src)
    if ext.lower() not in (".jpg", ".jpeg", ".png"): return tag
    w, h = img_size(fs)
    t = re.sub(r'\s(width|height)="[^"]*"', "", tag)
    attrs = f' width="{w}" height="{h}"'
    if "decoding=" not in t: attrs += ' decoding="async"'
    t = re.sub(r"\s*/?>$", attrs + " data-fp-img>", t)
    cands = []
    for suffix in ("-480", "-960", ""):
        wp = os.path.join(ROOT, stem + suffix + ".webp")
        if os.path.exists(wp): cands.append(f"{url(stem + suffix)}.webp {img_size(wp)[0]}w")
    if not cands: return t
    return f'<picture><source type="image/webp" srcset="{", ".join(cands)}" sizes="{PHOTO_SIZES}">{t}</picture>'


# ---------- structured data ----------
def fix_ld(obj, page, page_image):
    """Return normalised JSON-LD object (or None to drop)."""
    def walk(o, top):
        if isinstance(o, list): return [walk(x, False) for x in o]
        if not isinstance(o, dict): return o
        o = {k: walk(v, False) for k, v in o.items() if k not in ("aggregateRating", "review")}
        typ = o.get("@type")
        if typ == "LocalBusiness":
            if top:
                biz = dict(BUSINESS)
                img = o.get("image") or page_image
                if img: biz["image"] = img
                if o.get("description"): biz["description"] = o["description"]
                return biz
            return dict(PROVIDER_REF)
        if typ == "Service" and suburb_of(page):
            o["areaServed"] = {"@type": "Place", "name": SUBURBS[suburb_of(page)[1]][0] + ", WA"}
        if "offers" in o or (typ == "Service" and section_of(page) in SERVICE_MIN_PRICE):
            off = o.get("offers")
            sec = section_of(page)
            if sec in SERVICE_MIN_PRICE:
                o["offers"] = {"@type": "Offer", "priceCurrency": "AUD",
                               "priceSpecification": {"@type": "PriceSpecification", "minPrice": SERVICE_MIN_PRICE[sec], "priceCurrency": "AUD"},
                               "description": f"Standard installation from ${SERVICE_MIN_PRICE[sec]}"}
            elif isinstance(off, dict) and not (off.get("price") or off.get("priceSpecification") or off.get("lowPrice")):
                del o["offers"]
        return o
    return walk(obj, True)


def norm_text(s):
    s = html.unescape(s).replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def visible_text(t):
    body = t.split("<body", 1)[-1]
    body = re.sub(r"<(script|style)\b.*?</\1>", " ", body, flags=re.S)
    return norm_text(re.sub(r"<[^>]+>", " ", body))


def process_ld(t, page):
    og = re.search(r'<meta property="og:image" content="([^"]+)"', t)
    page_image = og.group(1) if og else None
    visible = visible_text(t)
    def rep(m):
        raw = m.group(2)
        try: obj = json.loads(raw)
        except json.JSONDecodeError as e: raise SystemExit(f"{page}: invalid JSON-LD: {e}")
        if isinstance(obj, dict) and obj.get("@type") == "FAQPage":
            # Google requires FAQ markup to match content visible on the page.
            obj["mainEntity"] = [q for q in obj.get("mainEntity", []) if norm_text(q.get("name", "")) in visible]
            if not obj["mainEntity"]:
                return ""
        new = fix_ld(obj, page, page_image)
        body = json.dumps(new, indent=2, ensure_ascii=False)
        body = "\n".join("  " + line for line in body.splitlines())
        return f"{m.group(1)}\n{body}\n  </script>"
    t = re.sub(r'(<script type="application/ld\+json">)(.*?)</script>', rep, t, flags=re.S)
    return re.sub(r"\n\s*<!-- FAQ Schema[^>]*-->\s*\n(\s*\n)", "\n\n", t)  # tidy orphaned comment if block removed


def fix_heading_levels(t):
    """Stack-based outline normalisation over the page body (outside <script>/<style>)."""
    start = t.find("<body")
    head, body = t[:start], t[start:]
    stack = []
    def rep(m):
        if m.group(0).startswith(("<script", "<style")): return m.group(0)
        lvl = int(m.group(1)); attrs = re.sub(r'\saria-level="\d"', "", m.group(2) or "")
        while stack and stack[-1] >= lvl: stack.pop()
        eff = len(stack) + 1
        stack.append(lvl)
        return f"<h{lvl}{attrs}" + (f' aria-level="{eff}"' if eff != lvl else "") + ">"
    body = re.sub(r"<(?:script|style)\b.*?</(?:script|style)>|<h([1-6])(\s[^>]*)?>", rep, body, flags=re.S)
    return head + body



BREADCRUMB_TOP_PAGES = {
    "about.html": "About Us",
    "blog.html": "Blog",
    "quote.html": "Request a Quote",
    "alkimos.html": "Alkimos Services",
    "privacy.html": "Privacy Policy",
    "antenna.html": "TV Antenna Installation & Repairs",
    "starlink.html": "Starlink Installation",
    "homewifi.html": "Home & Wi-Fi Upgrades",
    "nbn.html": "NBN Relocation & Troubleshooting",
    "datait.html": "Data Cabling & I.T. Services",
    "tvmount.html": "TV Wall Mounting",
}


def breadcrumb_jsonld(page, t):
    """Return a clean BreadcrumbList JSON-LD <script> block for indexable subpages, or None."""
    if page in ("index.html", "404.html", "thankyou.html", "wifi.html"):
        return None
    items = [("Home", SITE)]
    sub = suburb_of(page)
    if sub:
        svc_slug, sub_slug = sub
        svc_name, parent, _ = SUBURB_SERVICES[svc_slug]
        town = SUBURBS[sub_slug][0]
        items.append((BREADCRUMB_TOP_PAGES.get(parent, svc_name), SITE + parent))
        items.append((f"{svc_name} {town}", SITE + page))
    elif page in BLOG_SERVICE:
        items.append(("Blog", SITE + "blog.html"))
        m = re.search(r"<h1[^>]*>(.*?)</h1>", t, flags=re.S)
        label = html.unescape(re.sub(r"<[^>]+>", "", m.group(1))).strip() if m else page
        items.append((label, SITE + page))
    elif page in BREADCRUMB_TOP_PAGES:
        items.append((BREADCRUMB_TOP_PAGES[page], SITE + page))
    else:
        return None

    ld = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": idx, "name": name, "item": url_str}
            for idx, (name, url_str) in enumerate(items, start=1)
        ],
    }
    body = json.dumps(ld, indent=2, ensure_ascii=False)
    body = "\n".join("  " + line for line in body.splitlines())
    return f'<script type="application/ld+json">\n{body}\n  </script>'

# ---------- page transform ----------
def build_page(page, t):
    sec = section_of(page)
    # 1. Google tag (GA4) - adopt existing snippet(s), drop legacy inline conversion snippet
    t = re.sub(r"\s*<!-- Conversion Event Snippet -->\s*<script>\s*gtag\('event', 'conversion'.*?</script>", "", t, flags=re.S)
    t = put_block(t, "gtag", partial("gtag"),
                  adopt_pattern=r"(?:<!-- (?:Google tag|Google Global Tag)[^>]*-->\s*)?<script async src=\"https://www\.googletagmanager\.com/gtag/js\?id=[^\"]+\"></script>\s*<script>.*?</script>",
                  insert_before='<link rel="stylesheet" href="style.css">')
    # 2. Header
    hdr = partial("header")
    for key in SECTION_HOME:
        cur = ""
        if key == sec: cur = ' aria-current="page"' if SECTION_HOME[key] == page else ' aria-current="true"'
        hdr = hdr.replace("{{cur:%s}}" % key, cur)
    t = put_block(t, "header", hdr, adopt_pattern=r"(?:<!-- HEADER -->\s*)?(?:<a class=\"skip-link\"[^>]*>.*?</a>\s*)?<header\b.*?</header>")
    # 3. Footer
    ftr = partial("footer").replace("{{year}}", str(datetime.date.today().year))
    gbp = (f'<p class="footer-reviews"><a href="{html.escape(GBP_URL)}" target="_blank" rel="noopener" data-gbp-link>Read our Google reviews</a></p>'
           if GBP_URL else "")
    ftr = ftr.replace("{{gbp_link}}", gbp)
    ftr = re.sub(r"\n\s*\n", "\n", ftr)
    t = put_block(t, "footer", ftr, adopt_pattern=r"(?:<!-- FOOTER -->\s*)?<footer\b.*?</footer>")
    # 3b. BreadcrumbList JSON-LD structured data
    bc = breadcrumb_jsonld(page, t)
    if bc:
        t = put_block(t, "breadcrumbs", bc, insert_before="</head>")
    # 3c. Preload Space Grotesk latin subset on all pages to prevent inner-page font flicker
    if 'href="fonts/space-grotesk-latin.woff2"' not in t:
        t = re.sub(
            r'(<link\s+rel="stylesheet"\s+href="style\.css"\s*/?>)',
            r'<link rel="preload" as="font" href="fonts/space-grotesk-latin.woff2" type="font/woff2" crossorigin>\n  \1',
            t,
            count=1,
        )
    # 4. Font Awesome was only used for the Facebook icon (now inline SVG)
    t = re.sub(r'\s*<!-- Font Awesome -->', "", t)
    t = re.sub(r'\s*<link rel="stylesheet"\s+href="https://cdnjs\.cloudflare\.com/ajax/libs/font-awesome/[^"]+"[^>]*>', "", t)
    # 5. Image preloads of lazy, below-the-fold-on-mobile photos only compete with CSS/fonts
    t = re.sub(r'\s*<link rel="preload" as="image" href="images/[^"]+">', "", t)
    # 6. Skip-link target
    if "<main" in t:
        t = re.sub(r"<main(?![^>]*\bid=)([^>]*)>", r'<main id="main-content"\1>', t, count=1)
    else:  # homepage: wrap content between header and footer
        t = t.replace("<!-- fp:header:end -->", "<!-- fp:header:end -->\n\n  <main id=\"main-content\">", 1)
        t = t.replace("  <!-- fp:footer:start", "  </main>\n\n  <!-- fp:footer:start", 1)
    # 7. Structured data
    t = process_ld(t, page)
    # 8. Content photos -> <picture> + intrinsic size
    t = re.sub(r'<img\b[^>]*\bsrc="images/[^"]+"[^>]*>', lambda m: m.group(0) if 'class="logo"' in m.group(0) else picture_for(m), t)
    # 9. Suburb pages: genuine nearby-area + sibling-page links (generated, kept consistent)
    if suburb_of(page):
        t = put_block(t, "areas", area_links(page),
                      insert_before=re.search(r'\n(\s*)<section class="[a-z-]*cta"', t) and
                      re.search(r'<section class="[a-z-]*cta"[^>]*>', t).group(0))
    # 10. Heading outline: where a heading skips levels (e.g. h1 -> h3), expose the correct level with
    #     aria-level so assistive tech gets a proper outline; tag/CSS (and so appearance) unchanged.
    t = fix_heading_levels(t)
    # 11. Thank-you page marks itself so analytics.js only counts genuine submissions there
    if page == "thankyou.html" and "data-lead-confirmation" not in t:
        t = t.replace("<body>", '<body data-lead-confirmation>', 1)
    # 12. GA4 page context on <body> (service / suburb / page type) for enquiry reporting
    t = tag_body(t, page)
    return t


def main():
    check = "--check" in sys.argv
    changed = []
    for path in sorted(glob.glob(os.path.join(ROOT, "*.html"))):
        page = os.path.basename(path)
        if SKIP_PAGES.search(page): continue
        old = read(path)
        new = build_page(page, old)
        if new != old:
            changed.append(page)
            if not check: open(path, "w", encoding="utf-8").write(new)
    if check:
        if changed: print("out of date:", ", ".join(changed)); sys.exit(1)
        print("all pages in sync")
    else:
        print(f"updated {len(changed)} page(s)" + (": " + ", ".join(changed) if changed else ""))


if __name__ == "__main__":
    main()
