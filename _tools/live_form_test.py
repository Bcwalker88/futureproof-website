#!/usr/bin/env python3
"""Controlled test of the enquiry form - DRY RUN unless --confirm is given.

  # dry run against the local dev copy (nothing is sent anywhere):
  python _tools/live_form_test.py --base http://127.0.0.1:8765/
  # REAL submission (sends ONE email via Formspree) - only with the owner's approval:
  python _tools/live_form_test.py --base https://futureproofantenna.com.au/ --confirm

The page is opened with ?fp_test=1, so the email subject says "TEST enquiry - please ignore", GA4 events are
flagged debug_mode (GA4 DebugView); the Google Ads tag was removed (Dec 2026), and the check below also confirms
no Ads conversion is sent. Test contact details are clearly fake.
Requires: pip install playwright; a Chromium (default /usr/bin/chromium-browser, override with --chrome).
"""
import argparse, json, sys, time
from playwright.sync_api import sync_playwright

ap = argparse.ArgumentParser()
ap.add_argument("--base", default="https://futureproofantenna.com.au/")
ap.add_argument("--page", default="quote.html", choices=["quote.html", "index.html"])
ap.add_argument("--confirm", action="store_true", help="actually submit (sends one real email)")
ap.add_argument("--chrome", default="/usr/bin/chromium-browser")
a = ap.parse_args()
base = a.base if a.base.endswith("/") else a.base + "/"

result = {"mode": "LIVE SUBMISSION" if a.confirm else "DRY RUN (nothing sent)", "page": base + a.page, "time": time.strftime("%F %T %z")}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=a.chrome)
    ctx = b.new_context(viewport={"width": 1280, "height": 900})
    page = ctx.new_page()
    captured = {}
    def on_route(route):
        req = route.request
        if "formspree.io" in req.url and req.method == "POST":
            captured["url"] = req.url
            captured["body"] = req.post_data or ""
            if not a.confirm:
                return route.fulfill(status=200, content_type="application/json", body='{"ok":true,"dry_run":true}')
        return route.continue_()
    page.route("**/*", on_route)
    responses = []
    page.on("response", lambda r: responses.append((r.status, r.url)) if "formspree.io" in r.url else None)
    page.goto(base + a.page + "?fp_test=1", wait_until="networkidle")
    f = page.locator("#quote-form")
    f.locator("#name").fill("TEST - Website form check")
    f.locator("#phone").fill("0400000000")
    if f.locator("#email").count(): f.locator("#email").fill("test-please-ignore@example.com")
    f.locator("#service").select_option("Antenna Installation")
    if f.locator("#address").count(): f.locator("#address").fill("TEST ONLY - no visit required")
    if f.locator("#suburb").count(): f.locator("#suburb").fill("TEST ONLY")
    for sel in ("#roof-type", "#storeys"):
        if f.locator(sel).count(): f.locator(sel).select_option(index=1)
    if f.locator("#message").count(): f.locator("#message").fill("Automated website form test. Please ignore - no action required.")
    f.locator("#consent").check()
    try:
        with page.expect_navigation(timeout=20000):
            f.locator("button[type=submit]").click()
        result["redirected_to"] = page.url
    except Exception as e:
        result["redirected_to"] = None
        result["feedback_text"] = page.locator("#quote-feedback").inner_text() if page.locator("#quote-feedback").count() else ""
    page.wait_for_timeout(1500)
    dl = page.evaluate("()=>JSON.parse(JSON.stringify((window.dataLayer||[]).map(x=>Array.from(x))))")
    result["formspree_request"] = captured.get("url")
    import re as _re
    result["payload_fields"] = sorted(set(_re.findall(r'name="([^"]+)"', captured.get("body", ""))))
    result["payload_has_test_label"] = "TEST enquiry" in captured.get("body", "") or "Test submission" in captured.get("body", "")
    result["formspree_response"] = responses[-1][0] if responses else ("simulated 200" if not a.confirm else None)
    result["thankyou_events"] = [x[1:] for x in dl if x and x[0] == "event"]
    result["ads_conversion_sent"] = any(x[:2] == ["event", "conversion"] for x in dl)
    b.close()

print(json.dumps(result, indent=2))
ok = result.get("redirected_to", "") and result["redirected_to"].endswith("thankyou.html") and result["payload_has_test_label"] and not result["ads_conversion_sent"]
print("\nRESULT:", "PASS" if ok else "CHECK OUTPUT")
sys.exit(0 if ok else 1)
