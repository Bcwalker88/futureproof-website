# Future Proof website – maintenance guide

Plain static HTML hosted on **GitHub Pages** (`main` branch → https://futureproofantenna.com.au).
Folders starting with `_` (`_partials`, `_tools`, `_docs`) are **never published** (GitHub Pages/Jekyll skips them).

Primary development copy: `home-ai:/home/brnadon/Development/futureproof-website` (local SSD).
The UGREEN NAS keeps backups only (see *Backups*).

## Everyday edits

| I want to… | Do this |
|---|---|
| Change text/prices on one page | Edit that `.html` file directly. |
| Change the menu, logo, footer, phone in footer, Google tag | Edit `_partials/header.html`, `_partials/footer.html` or `_partials/gtag.html`, then run `python3 _tools/build.py`. **Never edit inside `<!-- fp:…:start -->` blocks in pages – they are overwritten.** |
| Add a photo | Put the original (any size) in `images/`, run `~/Development/.venv-futureproof/bin/python _tools/images.py` (strips GPS/EXIF, resizes, makes WebP), reference it with `<img src="images/name.jpg" alt="…" loading="lazy">`, then run `python3 _tools/build.py` (adds WebP + width/height). |
| Add your Google Business Profile link | Set `GBP_URL` in `_tools/build.py`, run `python3 _tools/build.py`. Adds “Read our Google reviews” to every footer and `sameAs` to the business schema. |
| Add a new page | Copy a similar page, change title/description/canonical/H1/content, add it to `sitemap.xml`, run `python3 _tools/build.py`. |

## Performance notes (home page)

* **Hero photo**: it is a CSS background (`home.css`, `.home-page .hero::before`), so `index.html` preloads it with
  `fetchpriority="high"`: phones (≤600px) get `tv-antenna-installation-butler-wa-960.webp`, larger screens the full
  `.webp`. If you change the hero photo, change **both** preload lines in `index.html` **and** both URLs in `home.css`,
  otherwise the browser downloads two images.
* **Font**: Space Grotesk is self-hosted in `fonts/` (`@font-face` + preload in the `index.html` head; licence
  `fonts/OFL.txt`). Do not re-add the Google Fonts `<link>`: it was render-blocking and caused a layout shift.
* **Google tag**: it is the main remaining cost on mobile (Total Blocking Time). See the GitHub Pages and Google tag
  notes in the performance audit (Dec 2026) before changing how it loads; never delay it without checking analytics (Google Ads tag already removed Dec 2026).

## Blog guides

Articles are plain pages named `blog-*.html` (copy one as a template, update title/description/canonical/BlogPosting schema and `sitemap.xml`, run `build.py`). Use only genuine photos and general guidance - no unverified results or testimonials. Update `datePublished` when an article goes live.

## Testing tracking / the form

Add `?fp_test=1` to any URL: GA4 events go to DebugView and enquiry emails are labelled TEST. `?fp_test=0` switches it off. See `_docs/LIVE-FORM-TEST-PLAN.md`.

## Before every commit / deploy

```bash
cd ~/Development/futureproof-website
python3 _tools/build.py            # sync shared blocks
~/Development/.venv-futureproof/bin/python _tools/check.py      # must say 0 error(s)
~/Development/.venv-futureproof/bin/python _tools/regress.py . ~/Development/futureproof-reports/latest --quick   # optional browser tests
```

`check.py` blocks superseded claims (old prices, 3-year warranty, 1,800+ jobs, rating markup) – update its `BANNED`
list if the business facts genuinely change. It also fails if any visible text looks like code (escaped HTML, JS,
CSS, `{{template}}` placeholders), if anything follows `</body>`/`</html>`, or if tags are left open (markup that
could show up as text on the page).

`regress.py` (browser) repeats that visible-code check on every page at every viewport (including the footer and
anything after it) and runs the desktop **hover-then-click** test on the Services menu. It exits non-zero and prints
`FAIL …` lines if either breaks.

## Tracking reference

* GA4 `G-H5PS6H8108` – tag in `_partials/gtag.html`. **GA4 only**: the Google Ads tag (`AW-17678695746`) and its
  lead conversion were removed on 2026-12-04 (no paid campaigns; it cost ~7–10 mobile PageSpeed points).
  `check.py` fails if an Ads tag/conversion reappears or GA4 goes missing; `regress.py` fails if a GA4 event breaks.
* `analytics.js` events: `click_to_call` (phone link tapped = intent, *not* a completed call), `form_start`,
  `generate_lead` (fires once on `thankyou.html` after a real Formspree submission, with a unique `transaction_id`).
* If paid campaigns restart: link GA4 to Google Ads (GA4 *Admin → Product links*) and import `generate_lead` as the
  **Primary** conversion – no site change needed. Re-adding the Ads tag (`git revert` of the removal commit) is only
  needed for Ads remarketing audiences or Google forwarding-number call tracking.
* Search Console is verified by a **DNS TXT record** (`google-site-verification=…` on futureproofantenna.com.au), not
  by a file or meta tag on the site, so site changes cannot break it. Do not delete that DNS record.
* Mark `generate_lead` and `click_to_call` as **key events** in GA4 (Admin → Events) to report/import them.
* Testing from home: your network DNS blocks `googletagmanager.com` (resolves to 0.0.0.0). Use mobile data or
  allow-list it, otherwise Tag Assistant / GA4 DebugView show nothing.

## Branches & deploy

* Work on a branch (e.g. `dev/…`), merge to `main` only when approved. **Pushing `main` publishes the live site.**
* Rollback: `git revert <commit>` (or reset `main` to the previous commit) and push.

## Backups

* `~/Development/futureproof-tools/futureproof-backup.sh` runs every 6 h (systemd user timer
  `futureproof-backup.timer`): git bundle of all branches + working tree (incl. uncommitted) in
  `~/backups/futureproof-website/<timestamp>/`, skipped when nothing changed, last 60 kept locally.
* Copies to the NAS (`Future Proof Cabling Backups/server-snapshots/`) once `~/.config/futureproof-backup/nas.cred`
  exists. Never deletes anything on the NAS.
* Restore: `git clone <snapshot>/repo.bundle restored && tar -xzf <snapshot>/worktree.tar.gz`.

## Visual preview in VS Code (Home AI copy)
Open `Desktop\Future Proof Website (Home AI).code-workspace` on the Windows PC (Remote-SSH host
`futureproof-homeai`). Click **Go Live** in the status bar, then open `http://localhost:5500` (port forwarded
automatically; see the PORTS panel). The old NAS folder is archived; its Live Server shows a warning page.
Live Server does not imitate GitHub Pages exactly (no 404.html or extensionless URLs); `_tools/regress.py` does.
