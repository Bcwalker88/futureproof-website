# Controlled live enquiry-form test

**Step A done 2026-11-26 18:40 AWST (approved):** dry run PASS, then ONE real submission: Formspree HTTP 200,
redirect to thankyou.html, test label in payload, `generate_lead` with `debug_mode`/`fp_test`, **Ads conversion not sent**.
Output: `~/Development/futureproof-reports/live-form-test-stepA.txt`. Awaiting owner confirmation that the email arrived.

**Goal:** prove a real enquiry reaches your inbox and the GA4 tracking works, without polluting reports.
(Since 2026-12-04 the site has no Google Ads tag; the `ads_conversion_sent` check remains as a safeguard and must be false.)

## Safeguards built in
- Test mode `?fp_test=1`: the email subject is **"TEST enquiry - please ignore (website form test)"** and it
  includes a "Test submission: YES" field. GA4 events are sent with `debug_mode` (GA4 DebugView only).
  No Google Ads conversion is sent (the Ads tag was removed on 2026-12-04).
- The test details are clearly fake: "TEST - Website form check", 0400 000 000, test-please-ignore@example.com.
- `_tools/live_form_test.py` is a **dry run by default** (the request is intercepted and nothing is sent).
  It submits for real only with `--confirm`, and only **one** submission per run.
- It counts as 1 submission against your Formspree plan's monthly limit.

## Step A: pre-deployment test (recommended)
Proves Formspree delivery and the new form code before anything goes live. The form runs from the local
dev copy, and only the Formspree request goes out.
```bash
cd ~/Development/futureproof-website
python3 -m http.server 8765 --bind 127.0.0.1 &          # local copy of the dev branch
~/Development/.venv-futureproof/bin/python _tools/live_form_test.py --base http://127.0.0.1:8765/            # dry run
~/Development/.venv-futureproof/bin/python _tools/live_form_test.py --base http://127.0.0.1:8765/ --confirm  # ONE real email
kill %1
```
**Pass when:** the script prints `RESULT: PASS`, the Formspree response is 200, it redirected to
thankyou.html, `ads_conversion_sent` is false, **and** the TEST email arrives in your inbox (check spam).
Then: in Formspree, check the submission and mark it as spam/delete it if you like.

## Step B: post-deployment check (after you approve deployment)
1. On your phone (mobile data), open `https://futureproofantenna.com.au/quote.html?fp_test=1`, submit the form
   with the test details above, and confirm the thank-you page and the TEST email.
2. In GA4 DebugView, check that `form_start` and `generate_lead` appear with `fp_test = true`.
3. Open `https://futureproofantenna.com.au/?fp_test=0` to switch test mode off in that browser tab.
4. Optional: `_tools/live_form_test.py --base https://futureproofantenna.com.au/ --confirm` (one more email).

## If it fails
- No email: check the Formspree dashboard (form `mjkpvyop`) for the submission, the account's email
  verification and the plan limit; check your spam folder.
- No redirect / an error message on the page: run the dry run to see the payload; check the browser console.
- Rollback: nothing to roll back for Step A (no site change). For Step B, see the deployment rollback in MAINTENANCE.md.
