#!/usr/bin/env python3
"""Static site checks - run before every commit/deploy:  python3 _tools/check.py
Exit code 0 = all good. Stdlib only (image metadata check runs only if Pillow is installed).
"""
import glob, html, json, os, re, subprocess, sys, urllib.parse
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
errors, warnings = [], []
def err(m): errors.append(m)
def warn(m): warnings.append(m)

# Superseded / unconfirmed commercial claims that must not come back (owner decisions 2026-11-26).
BANNED = {
    "From $280": "antenna standard install is from $299",
    "from $350": "Wi-Fi upgrades are individually quoted",
    "$420": "Wi-Fi upgrades are individually quoted",
    "$1,950": "Wi-Fi upgrades are individually quoted",
    "From $1,350": "Future Proof Shield is a custom quote",
    "1,800+": "completed jobs claim is 1100+",
    "3 years": "workmanship warranty is 12 months",
    "3 Years": "workmanship warranty is 12 months",
    "3 yrs": "workmanship warranty is 12 months",
    "48 hrs": "use approved same/next-day wording",
    "12 hrs": "use approved same/next-day wording",
    "aggregateRating": "no unverified rating markup",
    "font-awesome": "Font Awesome removed (inline SVG icon)",
    # Unverifiable statistics / testimonials / hidden text removed 2026-11-26 (owner request)
    "1,200+": "unverified statistic", "320+": "unverified statistic", "700+": "unverified statistic",
    "420+": "unverified statistic", "280+": "unverified statistic", "300+ Wi-Fi": "unverified statistic",
    "TV mounts completed": "unverified statistic", "since 2018": "unverified claim",
    "100% satisfaction": "unverified claim", "3.7x": "unverified claim", "Same Day Resolved": "unverified claim",
    "Mbps in every room": "unverified performance claim", "Performance snapshots": "templated case studies",
    "Real numbers from last week": "templated case studies", "Google Review": "unverifiable testimonial",
    "&ldquo;": "testimonial quotes removed (add only genuine, linkable Google reviews)",
    'class="sr-only" aria-hidden="true"': "hidden keyword text (Google spam policy)",
    "$499": "standard Starlink install is from $399 (owner-confirmed)",
    "$499 flat": "standard Starlink install is from $399",
    # Unverified job stories / suburb photo captions replaced 2026-12-05 (owner request). Restore a suburb only
    # once the owner confirms where the photo/job really was (see _docs/LOCAL-SEO-STRATEGY.md).
    "Recent result •": "unverified job story - use 'Typical job' or a confirmed case study",
    "Recent Result •": "unverified job story - use 'Typical job' or a confirmed case study",
    "on-site precision fitting": "templated suburb caption", "bedroom wall mount": "templated suburb caption",
    "Double brick lounge install in": "templated suburb caption", "salt-proof upgrade": "unverified caption",
}

class P(HTMLParser):
    def __init__(s):
        super().__init__(); s.refs = []; s.h1 = 0; s.title = ""; s._t = False; s.meta = {}; s.canon = None; s.imgs = []; s.ids = set()
    def handle_starttag(s, tag, a):
        a = dict(a)
        if a.get("id"): s.ids.add(a["id"])
        for k in ("href", "src"):
            if a.get(k): s.refs.append((tag, a[k]))
        if a.get("srcset"):
            for part in a["srcset"].split(","):
                s.refs.append((tag, part.strip().split(" ")[0]))
        if tag == "h1": s.h1 += 1
        if tag == "title": s._t = True
        if tag == "meta" and a.get("name"): s.meta[a["name"]] = a.get("content", "")
        if tag == "link" and a.get("rel") == "canonical": s.canon = a.get("href")
        if tag == "img": s.imgs.append(a)
    def handle_endtag(s, tag):
        if tag == "title": s._t = False
    def handle_data(s, d):
        if s._t: s.title += d

# ---------- visible code / markup leaks ----------
# Text a visitor can see must never look like HTML, JS, CSS or template code (e.g. escaped markup shown as
# text, a <script> with a broken opening tag, CSS pasted outside <style>, text after </html>).
CODE_IN_TEXT = re.compile(
    r"</?[a-zA-Z][a-zA-Z0-9-]*(\s[^<>]*)?/?>|<!--|-->|<\?php|\{\{|\}\}|\[object Object\]"
    r"|\bfunction\s*\(|=>\s*[{(]|\b(?:const|let|var)\s+[A-Za-z_$][\w$]*\s*=|\b(?:document|window)\.[A-Za-z]"
    r"|addEventListener|@media\b|@import\b|[.#]?[a-z][\w-]*\s*\{\s*[a-z-]+\s*:[^}]*;|\bundefined\b|\bNaN\b")
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
IMPLIED_CLOSE = {"p", "li", "dt", "dd", "option", "optgroup", "tr", "td", "th", "thead", "tbody", "tfoot", "colgroup",
                 "caption", "rt", "rp", "html", "head", "body"}
RAW = {"script", "style", "template", "noscript", "title", "textarea"}

class Visible(HTMLParser):
    """Collects text a browser would render, plus nesting problems that can make markup show as text."""
    def __init__(s):
        super().__init__(convert_charrefs=True); s.stack = []; s.issues = []; s.done = None
    def handle_starttag(s, tag, a):
        if s.done: s.issues.append(f"line {s.getpos()[0]}: <{tag}> after </{s.done}>")
        if tag not in VOID: s.stack.append((tag, s.getpos()[0]))
    def handle_endtag(s, tag):
        if tag in ("body", "html"): s.done = s.done or tag
        if tag in VOID: return
        if not any(t == tag for t, _ in s.stack): s.issues.append(f"line {s.getpos()[0]}: stray </{tag}>"); return
        while s.stack[-1][0] != tag:
            t, ln = s.stack.pop()
            if t not in IMPLIED_CLOSE: s.issues.append(f"line {ln}: <{t}> not closed before </{tag}> (line {s.getpos()[0]})")
        s.stack.pop()
    def handle_data(s, d):
        txt = " ".join(d.split())
        if not txt or any(t in RAW for t, _ in s.stack): return
        if s.done: s.issues.append(f"line {s.getpos()[0]}: text after </{s.done}>: {txt[:70]!r}"); return
        if not any(t == "body" for t, _ in s.stack): return  # e.g. whitespace/text in <head> is not rendered
        m = CODE_IN_TEXT.search(txt)
        if m: s.issues.append(f"line {s.getpos()[0]}: visible code-like text {m.group(0)!r} in {txt[:80]!r}")

def visible_issues(src):
    v = Visible(); v.feed(src); v.close()
    left = [f"<{t}> (line {ln})" for t, ln in v.stack if t not in IMPLIED_CLOSE]
    if left: v.issues.append("not closed at end of file: " + ", ".join(left))
    return v.issues

pages = sorted(glob.glob("*.html"))
for page in pages:
    t = open(page, encoding="utf-8").read()
    redirect_stub = 'http-equiv="refresh" content="0' in t
    p = P(); p.feed(t)
    # JSON-LD validity
    for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', t, re.S):
        try: json.loads(m.group(1))
        except json.JSONDecodeError as e: err(f"{page}: invalid JSON-LD ({e})")
    if t.count("<script") != t.count("</script>"): err(f"{page}: unbalanced <script> tags")
    for issue in visible_issues(t): err(f"{page}: {issue}")
    # banned strings
    vis = re.sub(r"<!--.*?-->", "", t, flags=re.S)
    for m in re.finditer(r"\blicen[cs](?:ed|ing)\b(?! electrician)", vis, re.I):
        err(f"{page}: \"{m.group(0)}\" - cabling is ACMA-registered, not licensed (owner decision 2026-11-26)")
    for m in re.finditer(r"file renamed|\btemp\d*\.html|lorem ipsum|\bTODO\b|\bFIXME\b|YOUR-[A-Z]", t, re.I):
        err(f"{page}: development text \"{m.group(0)}\"")
    for s, why in BANNED.items():
        if s in t: err(f"{page}: contains '{s}' - {why}")
    # Tracking: GA4 must stay on every page; the Google Ads tag was removed (owner decision 2026-12-04, no paid campaigns)
    if re.search(r"\bAW-\d{6,}|googleadservices\.com", vis): err(f"{page}: Google Ads tag/conversion found (removed Dec 2026)")
    if redirect_stub: continue
    if "gtag('config', 'G-H5PS6H8108')" not in t: err(f"{page}: GA4 config (G-H5PS6H8108) missing")
    # SEO basics
    if page not in ("404.html",):
        if p.h1 != 1: err(f"{page}: expected 1 <h1>, found {p.h1}")
        if not p.title.strip(): err(f"{page}: missing <title>")
        if not p.meta.get("description"): err(f"{page}: missing meta description")
        if not p.canon: err(f"{page}: missing canonical")
        elif page != "index.html" and not p.canon.endswith("/" + page): err(f"{page}: canonical {p.canon} does not match file")
    if "main-content" not in p.ids: err(f"{page}: missing #main-content (skip-link target)")
    if "<!-- fp:header:start" in t and 'src="script.js"' not in t: err(f"{page}: shared header needs script.js (menu button)")
    if 'http-equiv="refresh"' in t: err(f"{page}: timed meta refresh (WCAG 2.2.1) - only allowed in instant redirect stubs")
    if 'role="listitem"' in t: err(f"{page}: role=listitem (not allowed on article; use role=group containers)")
    # heading outline must not skip levels (aria-level overrides the tag level)
    prev = 0
    for m in re.finditer(r"<h([1-6])(\s[^>]*)?>", re.sub(r"<(script|style)\b.*?</\1>", "", t.split("<body", 1)[-1], flags=re.S)):
        lv = re.search(r'aria-level="(\d)"', m.group(2) or "")
        lvl = int(lv.group(1)) if lv else int(m.group(1))
        if prev and lvl > prev + 1: err(f"{page}: heading level jumps h{prev} -> h{lvl}")
        prev = lvl
    # images
    for a in p.imgs:
        src = a.get("src", "")
        if src.startswith("images/") and not (a.get("width") and a.get("height")): err(f"{page}: <img {src}> missing width/height")
        if "alt" not in a: err(f"{page}: <img {src}> missing alt")
    # internal references (case-sensitive like GitHub Pages)
    for tag, ref in p.refs:
        if re.match(r"^(https?:|mailto:|tel:|sms:|#|data:|javascript:)", ref) or not ref: continue
        path = urllib.parse.unquote(ref.split("#")[0].split("?")[0])
        if path in ("/", ""): continue
        fs = path.lstrip("/")
        if not os.path.exists(fs):
            err(f"{page}: broken reference {ref}")
        else:
            d, base = os.path.split(fs)
            if base not in os.listdir(d or "."): err(f"{page}: case mismatch {ref}")

# sitemap entries exist
sm = open("sitemap.xml", encoding="utf-8").read()
for loc in re.findall(r"<loc>https://futureproofantenna\.com\.au/([^<]*)</loc>", sm):
    if loc and not os.path.exists(loc): err(f"sitemap: {loc} does not exist")

for js in ("analytics.js", "script.js"):
    if re.search(r"\bAW-\d{6,}|send_to", open(js, encoding="utf-8").read()): err(f"{js}: Google Ads conversion code found (removed Dec 2026)")

# shared blocks in sync with _partials
r = subprocess.run([sys.executable, os.path.join("_tools", "build.py"), "--check"], capture_output=True, text=True)
if r.returncode: err("build.py --check: " + r.stdout.strip())

# image metadata (privacy) - optional
try:
    from PIL import Image
    for f in glob.glob("images/*"):
        if f.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
            im = Image.open(f)
            if len(im.getexif()) or im.info.get("exif"): err(f"{f}: contains EXIF metadata (run _tools/images.py)")
except ImportError:
    warn("Pillow not installed - image metadata check skipped")

for w in warnings: print("WARN ", w)
for e in errors: print("ERROR", e)
print(f"{len(pages)} pages checked: {len(errors)} error(s), {len(warnings)} warning(s)")
sys.exit(1 if errors else 0)
