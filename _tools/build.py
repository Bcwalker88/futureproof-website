#!/usr/bin/env python3
"""Keep the shared parts of every page in sync.   Run from anywhere:  python3 _tools/build.py
                                                   Check only (CI):  python3 _tools/build.py --check

The site stays plain static HTML (GitHub Pages serves the files as-is). Edit the shared
pieces ONCE in _partials/ and run this script; it rewrites the marked blocks in every page:

  <!-- fp:gtag:start -->   ... _partials/gtag.html   (GA4 + Google Ads tag, analytics.js)
  <!-- fp:header:start --> ... _partials/header.html (skip link, logo, nav; aria-current per page)
  <!-- fp:footer:start --> ... _partials/footer.html (NAP, service + service-area links)

It also normalises structured data (single LocalBusiness entity, no unverified ratings,
no empty offers), adds width/height + WebP <picture> sources to images/ photos, and keeps
<main id="main-content"> for the skip link. No third-party dependencies (stdlib only).

Business facts used in structured data live in BUSINESS below - change them here only.
"""
import datetime, glob, html, json, os, re, struct, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://futureproofantenna.com.au/"

# ---- Genuine business details (only facts already published on the site / confirmed by owner) ----
GBP_URL = ""  # Google Business Profile URL (e.g. https://g.page/r/...). Empty = no review link / sameAs.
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
SERVICE_MIN_PRICE = {"antenna": 299}

# Which nav item is "current" for each page (exact page -> aria-current="page", section -> "true").
SECTION = {"index.html": "home", "about.html": "about", "blog.html": "blog", "quote.html": "quote",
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
    return (f"<!-- fp:{name}:start (generated from _partials/{name}.html by _tools/build.py - edit the partial, not this block) -->\n"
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
        if "offers" in o:
            off = o["offers"]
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


# ---------- page transform ----------
def build_page(page, t):
    sec = section_of(page)
    # 1. Google tag (GA4 + Ads) - adopt existing snippet(s), drop legacy inline conversion snippet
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
    gbp = (f'<p class="footer-reviews"><a href="{html.escape(GBP_URL)}" target="_blank" rel="noopener">Read our Google reviews</a></p>'
           if GBP_URL else "")
    ftr = ftr.replace("{{gbp_link}}", gbp)
    ftr = re.sub(r"\n\s*\n", "\n", ftr)
    t = put_block(t, "footer", ftr, adopt_pattern=r"(?:<!-- FOOTER -->\s*)?<footer\b.*?</footer>")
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
    # 9. Thank-you page marks itself so analytics.js only counts genuine submissions there
    if page == "thankyou.html" and "data-lead-confirmation" not in t:
        t = t.replace("<body>", '<body data-lead-confirmation>', 1)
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
