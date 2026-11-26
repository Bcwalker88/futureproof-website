# Local SEO – content needed from the owner

The 18 suburb pages (Butler / Joondalup / Yanchep × 6 services) are 92–100 % identical apart from the suburb
name. Google treats near-duplicate location pages as "doorway pages" and may rank none of them. They can only be
made genuinely unique with **real** information – nothing below should be invented.

For each suburb page, please supply what you genuinely have (bullet points are fine):

| Needed | Example of the kind of detail (replace with your real jobs) |
|---|---|
| 1–3 real jobs done in that suburb | street-level area only (no house numbers), what the problem was, what you installed/fixed |
| Real photos from that suburb | a photo from the job (GPS data is stripped automatically by `_tools/images.py`) |
| Local reception/installation conditions you actually see there | e.g. which transmitter direction you usually align to, common roof types, typical cable faults |
| Customer feedback **from your Google reviews** in that suburb | exact wording + first name/initial, only if the customer left it publicly |
| Suburbs you genuinely want to target next | e.g. Alkimos (your base), Clarkson, Quinns Rocks – only if you can supply real jobs there |

Also needed:

1. **Google Business Profile URL** → set `GBP_URL` in `_tools/build.py` (adds review link + schema `sameAs`).
2. Testimonials and unverifiable statistics were removed on 2026-11-26 (they were templated across suburbs). Add back only genuine Google reviews, quoted exactly with the reviewer first name, once GBP_URL is set.
3. Business hours (if you want them in the business schema).
