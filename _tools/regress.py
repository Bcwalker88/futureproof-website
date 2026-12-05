#!/usr/bin/env python3
"""Regression / audit harness for the Future Proof static site.

Usage: regress.py <site_dir> <out_dir> [--quick]
  - serves <site_dir> like GitHub Pages (case-sensitive, 404.html, extensionless .html)
  - blocks/mocks Google tags + Formspree so nothing real is sent
  - writes <out_dir>/results.json and screenshots
"""
import sys, os, json, re, threading, http.server, socketserver, functools, time, glob, urllib.parse
from playwright.sync_api import sync_playwright

SITE, OUT = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
QUICK = "--quick" in sys.argv
os.makedirs(os.path.join(OUT, "shots"), exist_ok=True)
PORT = int(os.environ.get("PORT", "8765"))
HERE = os.path.dirname(os.path.abspath(__file__))
AXE = os.path.join(HERE, "vendor", "axe.min.js")
CHROME = "/usr/bin/chromium-browser"

class GHPages(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def send_head(self):
        path = urllib.parse.urlsplit(self.path).path
        fs = self.translate_path(path)
        # case-sensitive check (Linux FS already is) + extensionless .html like GitHub Pages
        if not os.path.exists(fs) and os.path.exists(fs + ".html"):
            self.path = path + ".html"
        elif path.endswith("/") and os.path.isdir(fs):
            pass
        elif not os.path.exists(fs) or os.path.basename(fs).startswith(("_", ".")) or "/_" in path:
            nf = os.path.join(SITE, "404.html")
            body = open(nf, "rb").read() if os.path.exists(nf) else b"Not found"
            self.send_response(404); self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body))); self.end_headers()
            import io; return io.BytesIO(body)
        return super().send_head()

class TS(socketserver.ThreadingMixIn, http.server.HTTPServer):
    allow_reuse_address = True; daemon_threads = True

srv = TS(("127.0.0.1", PORT), functools.partial(GHPages, directory=SITE))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f"http://127.0.0.1:{PORT}/"

pages = sorted(os.path.basename(p) for p in glob.glob(os.path.join(SITE, "*.html"))
               if not re.search(r"DESKTOP-|^404\.html$|^wifi\.html$", os.path.basename(p)))
VIEWPORTS = {"mobile": (390, 844), "tablet": (820, 1180), "laptop": (1024, 768), "desktop": (1440, 900)}
if QUICK: VIEWPORTS = {"mobile": (390, 844), "tablet": (820, 1180), "desktop": (1440, 900)}

GTAG_STUB = "window.__gtagLoaded=true;"  # gtag() itself is defined inline by the page; this only replaces the remote lib

PROD = "https://futureproofantenna.com.au/"
CTYPES = {".html": "text/html; charset=utf-8", ".css": "text/css", ".js": "application/javascript", ".png": "image/png",
          ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp", ".svg": "image/svg+xml", ".ico": "image/x-icon"}

def route_external(route):
    u = route.request.url
    if u.startswith(PROD):  # absolute production links (e.g. form redirect) -> serve the local copy
        rel = urllib.parse.unquote(urllib.parse.urlsplit(u).path.lstrip("/")) or "index.html"
        fs = os.path.join(SITE, rel)
        if os.path.isfile(fs):
            return route.fulfill(status=200, body=open(fs, "rb").read(),
                                 content_type=CTYPES.get(os.path.splitext(fs)[1].lower(), "application/octet-stream"))
        return route.fulfill(status=404, body="not found")
    if "googletagmanager.com" in u or "google-analytics.com" in u or "googleadservices" in u or "doubleclick" in u:
        return route.fulfill(status=200, content_type="application/javascript", body=GTAG_STUB)
    if "formspree.io" in u:
        return route.fulfill(status=200, content_type="application/json", body='{"ok":true,"next":"/thankyou.html"}')
    if u.startswith(BASE) or "fonts.googleapis.com" in u or "fonts.gstatic.com" in u or "cdnjs.cloudflare.com" in u:
        return route.continue_()
    return route.abort()

INIT = r"""
window.__lcp=0; window.__cls=0;
try{ new PerformanceObserver(l=>{for(const e of l.getEntries()) window.__lcp=e.startTime;}).observe({type:'largest-contentful-paint',buffered:true});
     new PerformanceObserver(l=>{for(const e of l.getEntries()) if(!e.hadRecentInput) window.__cls+=e.value;}).observe({type:'layout-shift',buffered:true}); }catch(e){}
"""

LAYOUT_JS = r"""() => {
 const vw = window.innerWidth, se = document.scrollingElement;
 const r = el => el ? el.getBoundingClientRect() : null;
 const vis = el => { if(!el) return false; const s=getComputedStyle(el); const b=el.getBoundingClientRect(); return s.display!=='none' && s.visibility!=='hidden' && b.width>0 && b.height>0; };
 const logo = document.querySelector('header .logo'), nav = document.querySelector('.main-nav'), tog = document.querySelector('.nav-toggle');
 let overlap = [];
 if (vis(nav) && logo) { const L=r(logo); nav.querySelectorAll(':scope > ul > li').forEach(li=>{ const b=li.getBoundingClientRect(); if(b.left < L.right && b.right > L.left && b.top < L.bottom && b.bottom > L.top) overlap.push(li.textContent.trim().slice(0,20)); }); }
 const offenders = [];
 if (se.scrollWidth > vw + 1) document.querySelectorAll('body *').forEach(el=>{ const b=el.getBoundingClientRect(); if(b.right > vw + 1 && getComputedStyle(el).position!=='fixed' && offenders.length<6) offenders.push(el.tagName.toLowerCase()+(el.className&&typeof el.className==='string'?'.'+el.className.split(' ')[0]:'')+' r='+Math.round(b.right)); });
 const imgs=[...document.images].filter(i=>i.getAttribute('src'));  // ignore empty lightbox placeholders
 // Visible text that looks like HTML/JS/CSS/template code (same rule as _tools/check.py), plus any rendered
 // element or text placed after the footer.
 const CODE = /<\/?[a-zA-Z][a-zA-Z0-9-]*(\s[^<>]*)?\/?>|<!--|-->|<\?php|\{\{|\}\}|\[object Object\]|\bfunction\s*\(|=>\s*[{(]|\b(?:const|let|var)\s+[A-Za-z_$][\w$]*\s*=|\b(?:document|window)\.[A-Za-z]|addEventListener|@media\b|@import\b|[.#]?[a-z][\w-]*\s*\{\s*[a-z-]+\s*:[^}]*;|\bundefined\b|\bNaN\b/;
 const visibleCode = [];
 const tw = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
 while (tw.nextNode()) { const n = tw.currentNode, t = n.textContent.replace(/\s+/g,' ').trim(), el = n.parentElement;
   if (!t || !el || el.closest('script,style,noscript,template')) continue;
   const m = t.match(CODE); if (m && vis(el)) visibleCode.push(el.tagName.toLowerCase() + ': ' + JSON.stringify(m[0]) + ' in ' + JSON.stringify(t.slice(0,90))); }
 const foot = document.querySelector('footer'); const afterFooter = [];
 for (let e = foot && foot.nextSibling; e; e = e.nextSibling) {
   if (e.nodeType === 3 && e.textContent.trim()) afterFooter.push('text: ' + e.textContent.trim().slice(0,80));
   else if (e.nodeType === 1 && !['SCRIPT','STYLE','NOSCRIPT','TEMPLATE','LINK'].includes(e.tagName) && vis(e)) afterFooter.push('<' + e.tagName.toLowerCase() + '> ' + e.textContent.trim().slice(0,60)); }
 return { scrollW: se.scrollWidth, vw, hOverflow: se.scrollWidth > vw + 1, offenders,
   desktopNav: vis(nav), hamburger: vis(tog), navOverlapLogo: overlap,
   h1: document.querySelectorAll('h1').length, skipLink: !!document.querySelector('a.skip-link[href^="#"]'),
   imgsNoDims: imgs.filter(i=>!(i.getAttribute('width')&&i.getAttribute('height'))).length, imgs: imgs.length,
   brokenImgs: imgs.filter(i=>i.complete && i.naturalWidth===0 && i.loading!=='lazy').map(i=>i.getAttribute('src')),
   visibleCode, afterFooter,
   lcp: Math.round(window.__lcp), cls: Math.round(window.__cls*1000)/1000 };
}"""

res = {"pages": {}, "flows": {}, "meta": {"site": SITE, "time": time.strftime("%FT%T%z")}}
with sync_playwright() as p:
    br = p.chromium.launch(executable_path=CHROME)

    def new_ctx(w, h, mobile=False):
        c = br.new_context(viewport={"width": w, "height": h}, device_scale_factor=1, is_mobile=mobile, has_touch=mobile)
        c.route("**/*", route_external); c.add_init_script(INIT); return c

    for pg in pages:
        R = res["pages"][pg] = {}
        for vname, (w, h) in VIEWPORTS.items():
            ctx = new_ctx(w, h, vname in ("mobile", "tablet")); page = ctx.new_page()
            errs, failed, local_bytes = [], [], {"n": 0}
            page.on("console", lambda m: errs.append(m.text[:200]) if m.type == "error" else None)
            page.on("pageerror", lambda e: errs.append("PAGEERROR " + str(e)[:200]))
            def onresp(r):
                if r.url.startswith(BASE):
                    if r.status >= 400: failed.append(f"{r.status} {r.url[len(BASE):]}")
            page.on("response", onresp)
            page.goto(BASE + pg, wait_until="networkidle")
            page.evaluate("window.scrollTo(0, document.body.scrollHeight)"); page.wait_for_timeout(250)
            page.evaluate("window.scrollTo(0, 0)"); page.wait_for_timeout(250)
            L = page.evaluate(LAYOUT_JS)
            # hamburger usability
            if L["hamburger"]:
                page.click(".nav-toggle"); page.wait_for_timeout(200)
                L["mobileNavOpens"] = page.evaluate("()=>{const m=document.querySelector('.mobile-nav');return !!m && getComputedStyle(m).display!=='none' && [...m.querySelectorAll('a')].filter(a=>a.getBoundingClientRect().height>0).length}")
                L["toggleAriaExpanded"] = page.get_attribute(".nav-toggle", "aria-expanded")
                page.click(".nav-toggle")
            L["consoleErrors"], L["failedLocal"] = errs, failed
            if vname in ("mobile", "tablet", "desktop") and (not QUICK or pg in ("index.html", "quote.html", "antenna.html", "homewifi.html", "starlink.html", "nbn.html")):
                page.set_viewport_size({"width": w, "height": min(page.evaluate("document.body.scrollHeight"), 6000)})
                page.wait_for_timeout(150)
                page.screenshot(path=os.path.join(OUT, "shots", f"{pg[:-5]}_{vname}.png"))
            R[vname] = L; ctx.close()

        # throttled mobile performance (Lighthouse-like Slow 4G + 4x CPU), cold cache
        ctx = new_ctx(390, 844, True); page = ctx.new_page()
        cdp = ctx.new_cdp_session(page)
        cdp.send("Network.enable"); cdp.send("Network.setCacheDisabled", {"cacheDisabled": True})
        cdp.send("Network.emulateNetworkConditions", {"offline": False, "latency": 150, "downloadThroughput": 1.6*1024*1024/8, "uploadThroughput": 750*1024/8})
        cdp.send("Emulation.setCPUThrottlingRate", {"rate": 4})
        sizes = {}
        cdp.on("Network.loadingFinished", lambda e: sizes.__setitem__(e["requestId"], e.get("encodedDataLength", 0)))
        t0 = time.time(); page.goto(BASE + pg, wait_until="load", timeout=180000); load_s = time.time() - t0
        page.wait_for_timeout(1500)
        perf = page.evaluate("()=>({lcp:Math.round(window.__lcp),cls:Math.round(window.__cls*1000)/1000})")
        R["perf_slow4g"] = {"lcp_ms": perf["lcp"], "cls": perf["cls"], "load_s": round(load_s, 1), "transfer_kb": round(sum(sizes.values())/1024)}
        ctx.close()
        print(f"{pg:40s} LCP(slow4g)={perf['lcp']:6d}ms load={load_s:5.1f}s xfer={R['perf_slow4g']['transfer_kb']:5d}KB", flush=True)

    # accessibility (axe) on desktop + mobile
    if os.path.exists(AXE):
        axe_src = open(AXE, encoding="utf-8").read()
        for pg in pages:
            for vname in ("mobile", "desktop"):
                w, h = VIEWPORTS[vname]; ctx = new_ctx(w, h); page = ctx.new_page()
                page.goto(BASE + pg, wait_until="networkidle"); page.add_script_tag(content=axe_src)
                page.evaluate("document.querySelectorAll('[data-reveal]').forEach(e=>e.classList.add('is-visible'))"); page.wait_for_timeout(700)
                r = page.evaluate("async()=>{const r=await axe.run(document,{runOnly:['wcag2a','wcag2aa','wcag21a','wcag21aa','best-practice']});return r.violations.map(v=>({id:v.id,impact:v.impact,n:v.nodes.length,t:v.nodes.slice(0,3).map(n=>n.target.join(' '))}))}")
                res["pages"][pg].setdefault("axe", {})[vname] = r; ctx.close()

    json.dump(res, open(os.path.join(OUT, "results.json"), "w"), indent=1)  # save page results before flows

    # ---- tracking / conversion flows ----
    def dl(page): return page.evaluate("()=>JSON.parse(JSON.stringify((window.dataLayer||[]).map(a=>Array.from(a))))")
    def events(d, name): return [x for x in d if len(x) > 1 and x[0] == "event" and x[1] == name]
    F = res["flows"]
    def safe(name, fn):
        try: fn()
        except Exception as e: F[name] = {"ERROR": str(e).splitlines()[0][:200]}

    LANDING_PAGE = "tv-wall-mounting-butler.html"
    FORM_TEXT = ("Regression Test", "0400000000", "test@example.com", "1 Test St")  # typed values: must never reach GA4

    def submit_flow(form_page):
        ctx = new_ctx(1440, 900); page = ctx.new_page()
        try:
            # Land on a suburb page first, then go to the form: the lead must keep that landing page (Dec 2026).
            page.goto(BASE + LANDING_PAGE, wait_until="networkidle")
            page.goto(BASE + form_page, wait_until="networkidle")
            f = page.locator("#quote-form")
            f.locator("#name").click()
            f.locator("#name").fill("Regression Test"); f.locator("#phone").fill("0400000000")
            if f.locator("#email").count(): f.locator("#email").fill("test@example.com")
            f.locator("#service").select_option("Antenna Installation")
            for sel, val in (("#suburb", "Butler"), ("#address", "1 Test St, Butler WA 6036")):
                if f.locator(sel).count(): f.locator(sel).fill(val)
            for sel in ("#roof-type", "#storeys"):
                if f.locator(sel).count() and f.locator(sel).is_visible(): f.locator(sel).select_option(index=1)
            f.locator("#consent").check()
            before = dl(page)
            try:
                with page.expect_navigation(timeout=15000): f.locator("button[type=submit]").click()
                ok = True
            except Exception: ok = False
            page.wait_for_timeout(800)
            d1 = dl(page); url1 = page.url
            lead1 = events(d1, "generate_lead")
            page.reload(wait_until="networkidle"); page.wait_for_timeout(500); d2 = dl(page)
            F[f"submit_{form_page}"] = {"navigated": ok, "landed": url1.replace(BASE, "").replace(PROD, ""),
                "form_start_before_submit": len(events(before, "form_start")),
                "generate_lead_on_thankyou": len(lead1),
                "generate_lead_params": sorted(lead1[0][2]) if lead1 and len(lead1[0]) > 2 else None,
                "generate_lead_values": lead1[0][2] if lead1 and len(lead1[0]) > 2 else None,
                "form_start_values": (events(before, "form_start") or [[None, None, None]])[0][2],
                "form_text_sent_to_ga4": [v for v in FORM_TEXT if v.lower() in json.dumps(before + d1 + d2).lower()],
                "generate_lead_after_reload": len(events(d2, "generate_lead")),
                "ga4_configured_on_thankyou": any(x[:2] == ["config", "G-H5PS6H8108"] for x in d1),
                "google_ads_calls": len([x for x in before + d1 + d2 if (x[:1] == ["config"] and str(x[1:2]).startswith("['AW-")) or x[:2] == ["event", "conversion"]])}
        finally:
            ctx.close()
    safe("submit_quote.html", lambda: submit_flow("quote.html"))
    safe("submit_index.html", lambda: submit_flow("index.html"))

    def no_roof_flow():  # TV wall mounting should not demand roof type / storeys
        ctx = new_ctx(1440, 900); page = ctx.new_page()
        try:
            page.goto(BASE + "quote.html", wait_until="networkidle"); f = page.locator("#quote-form")
            f.locator("#name").fill("Regression Test"); f.locator("#phone").fill("0400000000"); f.locator("#email").fill("t@example.com")
            f.locator("#service").select_option("TV Wall Mounting"); f.locator("#address").fill("1 Test St, Butler WA 6036")
            f.locator("#consent").check()
            try:
                with page.expect_navigation(timeout=8000): f.locator("button[type=submit]").click()
                F["tv_mount_submit_without_roof_fields"] = "submitted"
            except Exception:
                F["tv_mount_submit_without_roof_fields"] = "blocked (roof fields required)"
        finally:
            ctx.close()
    safe("tv_mount_submit_without_roof_fields", no_roof_flow)

    def direct_thankyou():
        ctx = new_ctx(1440, 900); page = ctx.new_page(); page.goto(BASE + "thankyou.html", wait_until="networkidle"); page.wait_for_timeout(500)
        F["direct_thankyou_visit_leads"] = len(events(dl(page), "generate_lead")); ctx.close()
    safe("direct_thankyou_visit_leads", direct_thankyou)

    def tel_flow():
        ctx = new_ctx(390, 844, True); page = ctx.new_page(); page.goto(BASE + "index.html", wait_until="networkidle")
        page.evaluate("document.addEventListener('click',e=>{const a=e.target.closest('a[href^=\"tel:\"]'); if(a) e.preventDefault();})")
        tel = page.locator("main a[href^='tel:'], section a[href^='tel:']").first
        if tel.count(): tel.scroll_into_view_if_needed(); tel.click(); page.wait_for_timeout(300)
        d = dl(page); F["tel_click_events"] = [x[1:] for x in d if len(x) > 1 and x[0] == "event" and "call" in str(x[1])]
        # Suburb page phone click: must carry that page's service/suburb.
        page.goto(BASE + "antenna-installation-yanchep.html", wait_until="networkidle")
        page.evaluate("document.addEventListener('click',e=>{const a=e.target.closest('a[href^=\"tel:\"]'); if(a) e.preventDefault();})")
        tel = page.locator("main a[href^='tel:'], section a[href^='tel:']").first
        if tel.count(): tel.scroll_into_view_if_needed(); tel.click(); page.wait_for_timeout(300)
        F["tel_click_suburb_page"] = [x[2] for x in dl(page) if len(x) > 2 and x[:2] == ["event", "click_to_call"]]
        ctx.close()
    safe("tel_click_events", tel_flow)

    def dropdown_flow():  # keyboard + tap access to the Services menu on desktop
        ctx = new_ctx(1440, 900); page = ctx.new_page(); page.goto(BASE + "quote.html", wait_until="networkidle")
        r = {}
        if page.locator(".main-nav .dropbtn").count():
            page.focus(".main-nav .dropbtn"); page.keyboard.press("Enter"); page.wait_for_timeout(200)
            r["opens_with_keyboard"] = page.locator("#services-menu, .main-nav .dropdown-content").first.is_visible()
            page.keyboard.press("Escape"); page.mouse.move(5, 600); page.wait_for_timeout(200)
            r["escape_closes"] = not page.locator(".main-nav .dropdown-content").first.is_visible()
        else:
            r["services_menu_present"] = False
        F["desktop_services_menu_quote_page"] = r; ctx.close()
    safe("desktop_services_menu_quote_page", dropdown_flow)

    def hover_then_click():  # mouse users: hover Services, then click each service (regression 2026-11-26)
        out = {}
        for w in (1920, 1366, 1280):
            ctx = new_ctx(w, 900); page = ctx.new_page()
            for start in ("index.html", "antenna.html", "tvmount.html"):
                page.goto(BASE + start, wait_until="load")
                n = page.locator(".main-nav .dropdown-content a").count()
                for i in range(n):
                    page.goto(BASE + start, wait_until="load"); page.mouse.move(5, 700)
                    page.hover(".main-nav .dropbtn")
                    a = page.locator(".main-nav .dropdown-content a").nth(i); href = a.get_attribute("href")
                    bx = a.bounding_box(); page.mouse.move(bx["x"] + 15, bx["y"] + bx["height"] / 2, steps=4)
                    try:
                        with page.expect_navigation(timeout=4000): page.mouse.down(); page.mouse.up()
                        ok = page.url.split("?")[0].endswith("/" + href)
                    except Exception: ok = False
                    if not ok: out.setdefault("failed", []).append(f"{w}px {start} -> {href}")
                    out["clicks"] = out.get("clicks", 0) + 1
            ctx.close()
        out["ok"] = not out.get("failed")
        F["desktop_hover_then_click_services"] = out
    safe("desktop_hover_then_click_services", hover_then_click)

    def legacy():
        lg = {}
        for u in ("Quote.html", "DataIT.html", "HomeWifi.html", "wifi.html", "Antenna.html", "no-such-page.html", "old/deep/page.html"):
            ctx = new_ctx(1440, 900); page = ctx.new_page()
            try:
                resp = page.goto(BASE + u, wait_until="networkidle"); page.wait_for_timeout(1200)
                lg[u] = f"{resp.status if resp else '?'} -> {page.url.replace(BASE, '/')} | styled={page.evaluate('getComputedStyle(document.body).paddingTop')}"
            except Exception as e: lg[u] = "ERR " + str(e)[:80]
            ctx.close()
        F["legacy_urls_end_at"] = lg
    safe("legacy_urls_end_at", legacy)
    br.close()

json.dump(res, open(os.path.join(OUT, "results.json"), "w"), indent=1)
srv.shutdown()

# Hard failures: visible code/markup on any page or viewport, broken hover-then-click navigation, or GA4 tracking.
fails = []
for pg, R in res["pages"].items():
    for vname, L in R.items():
        if isinstance(L, dict):
            fails += [f"{pg} [{vname}] visible code: {x}" for x in L.get("visibleCode", [])]
            fails += [f"{pg} [{vname}] content after footer: {x}" for x in L.get("afterFooter", [])]
hc = res["flows"].get("desktop_hover_then_click_services", {})
if not hc.get("ok"): fails.append(f"desktop hover-then-click: {hc}")
# GA4 tracking (Google Ads removed Dec 2026): lead recorded exactly once per genuine submission, never on a
# direct/reloaded thank-you visit; form_start and click_to_call fire; no Google Ads config or conversion calls.
FL = res["flows"]; tracking_fails = []
for fp in ("submit_quote.html", "submit_index.html"):
    s = FL.get(fp, {})
    want = {"navigated": True, "landed": "thankyou.html", "form_start_before_submit": 1, "generate_lead_on_thankyou": 1,
            "generate_lead_after_reload": 0, "ga4_configured_on_thankyou": True, "google_ads_calls": 0}
    bad = {k: s.get(k) for k, v in want.items() if s.get(k) != v}
    if "transaction_id" not in (s.get("generate_lead_params") or []): bad["generate_lead_params"] = s.get("generate_lead_params")
    # Service / suburb / landing-page context (Dec 2026)
    gl = s.get("generate_lead_values") or {}
    want_gl = {"entry_page": "/tv-wall-mounting-butler.html", "entry_service": "tv_mounting", "entry_suburb": "butler",
               "lead_page": "/" + fp.replace("submit_", ""), "page_type": "quote" if "quote" in fp else "home",
               "page_service": "general", "page_suburb": "none", "service": "Antenna Installation"}
    bad.update({"generate_lead." + k: gl.get(k) for k, v in want_gl.items() if gl.get(k) != v})
    fs = s.get("form_start_values") or {}
    if fs.get("entry_page") != "/tv-wall-mounting-butler.html" or not fs.get("page_type"): bad["form_start_values"] = fs
    if s.get("form_text_sent_to_ga4"): bad["form_text_sent_to_ga4"] = s.get("form_text_sent_to_ga4")
    if bad: tracking_fails.append(f"{fp}: {bad}")
if FL.get("direct_thankyou_visit_leads") != 0: tracking_fails.append(f"direct thank-you visit leads: {FL.get('direct_thankyou_visit_leads')}")
if not any(e and e[0] == "click_to_call" for e in (FL.get("tel_click_events") or [])): tracking_fails.append(f"click_to_call: {FL.get('tel_click_events')}")
ts = (FL.get("tel_click_suburb_page") or [{}])[0] or {}
if (ts.get("page_service"), ts.get("page_suburb"), ts.get("page_type")) != ("antenna", "yanchep", "suburb"):
    tracking_fails.append(f"click_to_call on suburb page: {ts}")
fails += ["tracking " + x for x in tracking_fails]
print(f"visible-code check: {'FAIL' if any('visible code' in f or 'after footer' in f for f in fails) else 'pass'}"
      f" | hover-then-click: {'pass' if hc.get('ok') else 'FAIL'} ({hc.get('clicks', 0)} clicks)"
      f" | GA4 tracking: {'FAIL' if tracking_fails else 'pass'}")
for f in fails: print("FAIL", f)
print("done ->", OUT)
sys.exit(1 if fails else 0)
