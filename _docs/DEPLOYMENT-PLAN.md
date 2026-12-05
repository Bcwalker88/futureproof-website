# Deployment plan: performance + GA4-only tracking + internal linking (Dec 2026)

**Status (2026-12-05): DEPLOYED** – `main` = `c44e7a0` (fast-forward from `1ef7ad0`, owner-approved 2026-12-05).
Verified: `postdeploy_verify.py` PASS (159/159 files identical), all 35 sitemap URLs 200 + self-canonical + indexable,
live GA4 events delivered, live form dry run PASS, post-deploy Lighthouse saved in the perf-audit report folder.
Rollback tag (local): `pre-deploy-2026-12` = `1ef7ad0`.
Previous live site: `1ef7ad0` (deployed 27 Nov 2026).

**Later deployments (same branch, fast-forward, owner-approved):**
- `5ffbdca` – stray screenshots removed from the site root.
- `b5a4f1c` – location-neutral photo captions, unverified job stories relabelled "Typical job".
- GA4 enquiry tracking by service / suburb / landing page + Google Business Profile link prepared
  (`_docs/GA4-ENQUIRY-TRACKING.md`). Rollback: `git revert` that commit (normal push).
This deployment is a **normal fast-forward push** of `dev/audit-improvements-2026-11` to `main` (no force-push,
no history rewrite, no hosting/DNS/email change). GitHub Pages rebuilds automatically, usually within 1–2 minutes.

## What changes on the live site (3 commits on top of `1ef7ad0`)
1. **Performance** (`37782f7`)
   - Home page: Space Grotesk font self-hosted (`fonts/`, same Google Fonts v22 files, OFL licence) and preloaded;
     the render-blocking Google Fonts request and the font-swap layout shift are gone.
   - Home page: hero photo preloaded with high priority; phones get the existing 960px variant (visually identical).
   - All pages (`script.js`, `style.css`): no forced layout on load; off-screen reveal content hidden without animation.
2. **Tracking: Google Ads tag removed, GA4 kept** (owner decision 2026-12-04, no paid campaigns)
   - `gtag('config', 'AW-17678695746')` removed from every page; Ads lead conversion removed from `analytics.js`.
   - GA4 `G-H5PS6H8108` unchanged on every page. GA4 events unchanged: `generate_lead` (once per genuine
     submission, `transaction_id`), `form_start`, `click_to_call`; `?fp_test=1` test mode unchanged.
   - Guards: `check.py` fails if an Ads tag returns or GA4 is missing; `regress.py` fails if a GA4 event breaks.
3. **SEO: internal linking** (indexing investigation for `tv-wall-mounting-butler.html`, 2026-12-05)
   - The five service hubs that did not link to their suburb pages (`tvmount`, `antenna`, `starlink`, `homewifi`,
     `datait`) now do, with one sentence in the closing call-to-action (same pattern as `nbn.html`).
   - TV suburb pages: Service schema name fixed ("TV Wall Mounting Butler" etc. instead of "…Perth").
   - `sitemap.xml` `lastmod` updated for the 8 changed pages (no URL changes).
   - Report: `~/Development/futureproof-reports/seo-audit-2026-12/SUMMARY.md`. Main remaining cause of weak
     indexing = near-duplicate suburb pages; needs real local content from the owner (`LOCAL-SEO-CONTENT-BRIEF.md`).

Unchanged (apart from item 3): appearance, pricing, content, SEO metadata (titles, descriptions, canonicals, schema, OG), URLs,
`sitemap.xml`, `robots.txt`, navigation, enquiry forms (Formspree), Search Console verification (DNS TXT record).

Evidence (Lighthouse reports, screenshots, regression results): `~/Development/futureproof-reports/perf-audit-2026-12/`
(see `SUMMARY.md` there).

## Deployment (APPROVAL: deploy)
Push access: deploy key `github-fp` (push URL `git@github-fp:Bcwalker88/futureproof-website.git`).
```bash
cd ~/Development/futureproof-website
git fetch origin
git status -sb                                   # clean, on dev/audit-improvements-2026-11
test "$(git rev-parse origin/main)" = "$(git rev-parse 1ef7ad0)" && echo "GitHub unchanged"
python3 _tools/build.py --check && ~/Development/.venv-futureproof/bin/python _tools/check.py   # 0 error(s)
FORCE=1 ~/Development/futureproof-tools/futureproof-backup.sh       # fresh snapshot
git tag -a pre-deploy-2026-12 1ef7ad0 -m "Live site before Dec 2026 performance/GA4-only deploy"   # local only
git checkout main && git merge --ff-only dev/audit-improvements-2026-11
git push origin main                             # normal push (NOT --force)
git checkout dev/audit-improvements-2026-11
```
If `test` prints nothing, GitHub changed since testing: stop and re-check before merging.

## Verify (about 2–10 minutes after the push)
1. GitHub → **Actions** → "pages build and deployment" is green.
2. `python3 _tools/postdeploy_verify.py` → `RESULT: PASS` (every published file byte-for-byte the tested one,
   including `fonts/`). Pages caches for up to 10 minutes: if a few files differ, wait and re-run.
3. **GA4 still collecting** (on mobile data – the home network blocks googletagmanager.com):
   open `https://futureproofantenna.com.au/?fp_test=1`, browse, tap a phone link (cancel the call) →
   GA4 *Admin → DebugView* shows `page_view` and `click_to_call`; GA4 *Reports → Realtime* shows the visit.
4. Optional: live form test Step B (`_docs/LIVE-FORM-TEST-PLAN.md`) – `generate_lead` in DebugView.
5. PageSpeed Insights (https://pagespeed.web.dev/) for the home page, mobile and desktop; run 2–3 times
   (PSI varies run to run). Expect clearly better FCP/LCP/CLS/TBT than before.
6. Search Console: nothing to do (DNS verification); Settings → Ownership verification should still show verified.

## Google account follow-ups (owner, no site change)
- Google Ads: the website lead conversion `AW-17678695746/zHiCCMWq1LQbEML67e1B` stops receiving data. If the
  Ads account is kept, set it to Secondary or remove it so Ads does not report a broken conversion.
- If campaigns restart: link GA4 ↔ Google Ads and import `generate_lead` as the Primary conversion (see
  `SETUP-GUIDES.md` §3). Re-adding the Ads tag is only needed for remarketing audiences or call tracking.

## Rollback (normal push, no force)
Undo only the tracking change (restore the Google Ads tag), keep performance:
```bash
cd ~/Development/futureproof-website && git checkout main
git revert --no-edit "$(git log --format=%H -1 --grep='^Tracking: remove Google Ads tag')"
git push origin main
```
Undo everything (restore the site exactly as of 27 Nov 2026):
```bash
cd ~/Development/futureproof-website && git checkout main
git restore --source=1ef7ad0 --staged --worktree :/
git commit -m "Rollback: restore live site as of 27 Nov 2026 (1ef7ad0)"
git push origin main
```

## GitHub Pages limitations (cannot be fixed from the repository)
- Every file is served with `Cache-Control: max-age=600` (10 minutes); custom headers are not supported, so
  Lighthouse's "efficient cache lifetimes" warning remains. Only repeat visits are affected, not the score.
  A CDN in front (e.g. Cloudflare, DNS change) would be needed for long cache lifetimes.
- No custom response headers (no `Link: preload`, no 103 Early Hints), no control over compression.

## Not part of this deployment
Git history rewrite / force-push (see `GPS-HISTORY-REMEDIATION.md`, separate approval), hosting, DNS, email.
