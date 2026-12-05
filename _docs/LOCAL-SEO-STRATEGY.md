# Local SEO strategy – suburb pages (Dec 2026)

Status: accuracy corrections deployed 5 Dec 2026; content phases await owner material. Replaces the shorter `LOCAL-SEO-CONTENT-BRIEF.md`.
Rules: nothing invented (reviews, jobs, local facts); no suburb page removed; no URL changed; performance, design,
pricing and functionality preserved (every change goes through `check.py` + `regress.py` + Lighthouse).

## 1. Where things stand
- 18 suburb pages = 6 services × Butler / Joondalup / Yanchep. Each is **93–98 % identical** to its siblings
  (only the suburb name and the "nearby suburbs" line change). Google treats this pattern as doorway pages and
  usually indexes/ranks only one or two of each set.
- Technically the pages are fine (fast, indexable, canonical, in the sitemap, linked from their service page since
  5 Dec 2026). **The limiting factor is unique, genuine content.**
- No Alkimos page exists although Alkimos is the business base.
- Google Business Profile is not linked from the site (`GBP_URL` empty, schema `sameAs` = Facebook only).

## 2. Accuracy corrections (done 5 Dec 2026)
All suburb-specific photo captions/alt text and "Recent result" job stories were unverified (several photos were
captioned with a different suburb on each page, e.g. the same antenna photo as Butler, Eglinton and Morley).
They were replaced with descriptions of what each photo actually shows, and job stories were relabelled
"Typical job • <service>". The original wording is kept in **Appendix A** so any caption can be restored once you
confirm where the photo/job really was. `check.py` now blocks the removed templated wording.

## 3. Priorities
**Order:** Butler → Alkimos → Yanchep → Joondalup.
Butler and Alkimos are closest to the base (fastest response, most likely to have genuine jobs and reviews);
Yanchep/Two Rocks/Eglinton next; Joondalup is a larger, more competitive market further away, so it needs the
strongest genuine material to rank.

**Within each suburb, start with the services that bring most enquiries.** Without Search Console/GA4 data I
assume: TV antenna → TV wall mounting → NBN relocation → Starlink → Wi-Fi → data cabling. Please correct this
from your job history (or send the exports in section 6).

| Phase | Pages | Goal |
|---|---|---|
| 1 | ~~Fix section 2 captions (all suburbs)~~ **done** | Remove inaccurate local claims |
| 2 | Butler: antenna, TV mounting, NBN (then Starlink, Wi-Fi, data) | First genuinely unique pages |
| 3 | **One** Alkimos page (new URL, existing URLs untouched) covering the services you actually do there | Rank in your home suburb |
| 4 | Yanchep: same order | |
| 5 | Joondalup: same order | |

**Alkimos:** I recommend one strong "services in Alkimos" page rather than six new service × suburb pages, so the
duplicate-page problem is not repeated. It would only be built once you supply genuine Alkimos jobs/photos.

**Pages without genuine material:** keep them (no removal, no URL change), keep them linked, and revisit after the
phases above. Only if a page still has nothing unique after ~3 months would I suggest marking it `noindex`
(URL keeps working for visitors and backlinks) – a separate decision for later.

## 4. What makes a suburb page genuinely unique (target per page)
Aim for at least ~250–350 words that appear on no other page, from:
1. **1–3 real local jobs** – estate/street area (no house numbers), month/year, the problem, what was installed
   (brand/model), any challenge, the result. Short case-study block like the existing "Before / Works / After".
2. **2–4 real photos from that suburb** with true captions (before/after, the finished install, cable runs).
3. **Local conditions you actually see** there – e.g. roof types, typical antenna faults or signal issues,
   NBN connection types in the estates, common wall types in newer builds.
4. **Questions customers in that suburb really ask** → a short local FAQ (answered in your words).
5. **Genuine Google reviews** from customers in that suburb – exact wording, first name/initial, only after
   `GBP_URL` is set so the review can be verified.
6. **Estates/suburbs you genuinely cover** from that page.

Template sections (pricing, process, packages) stay shared – that's fine once the local part is substantial.

## 5. Information I need from you
Bullet points are fine; send photos at full size (GPS/EXIF is stripped automatically by `_tools/images.py`).

### Business (once)
- [ ] Google Business Profile URL (adds review link + schema `sameAs`)
- [ ] Business hours (schema + GBP consistency)
- [ ] Anything verifiable you want shown: ACMA cabling registration, public liability insurance, ABN,
      year the business started (only if you can stand behind it)
- [ ] Owner/technician name, short bio and a photo (helps trust on the About page and suburb pages)
- [ ] Service areas exactly as listed in your GBP

### Photos already on the server – please confirm
- [ ] `tv-wall-mount-perth.jpeg`, `tv-wall-mount-perth.1.jpeg` – suburb and type of job?
- [ ] `tv-antenna-installation-butler-wa.jpeg` – is it Butler? (also used on TV mounting pages)
- [ ] `butler installation.jpeg` (rooftop antenna on a Colorbond roof, **not used yet**) – Butler? which service?
- [ ] `Claremount Tv mount.png` (TV mounted on a white wall, **not used yet**) – Claremont, or another suburb?
- [ ] `NBN-butler-rapair*.jpg` – Butler NBN repair? (currently also shown on the Joondalup/Yanchep NBN pages)
- [ ] `starlink-installation-eglinton-wa*.jpg` – Eglinton? (Yanchep pages could use it legitimately)
- [ ] `clarkson-antenna-installation.jpeg` – Clarkson?

### Per suburb × service (Butler first)
| For each job | Example of the level of detail |
|---|---|
| Suburb / estate, month & year | "Butler, Brighton estate, Oct 2026" |
| Problem | "Pixelation on SBS and 7 after storms" |
| Work done | "Replaced corroded mast, new Hills antenna, re-terminated wall plates" |
| Result | "All channels stable, signal checked in every room" |
| Photos | before / after, with permission to publish |
| Review | Google review link if the customer left one |

Plus, per suburb: typical conditions you see, and common customer questions.

## 6. Data that would sharpen the priorities (optional, high value)
- Search Console → Performance → last 6 months, **Pages** and **Queries** tabs → Export (CSV).
- Search Console → Pages (indexing) → which suburb pages are "Crawled – currently not indexed" / "Duplicate".
- GA4 → Reports → Engagement → Landing page, with key events `generate_lead`, `click_to_call`.
- Rough count of jobs per suburb and service in the last 12 months (from your invoices).

## 7. Site-wide claims review (5 Dec 2026)
| Claim | Where | Status |
|---|---|---|
| Suburb photo captions, "Recent result" job stories | 21 pages | **Corrected** (section 2) |
| "1100+ jobs/callouts completed" | home, about, quote, service pages | Owner-confirmed (Nov 2026) – kept |
| "ACMA-registered (T44288) and insured" | about, home, guides | Owner-confirmed – kept |
| "12 months workmanship warranty", "from $299/$399" prices | various | Owner-confirmed – kept |
| **"★★★★★ 5-Star Rated Local Business"** | hero of 26 pages; "Google 5.0 rated" (blog); "5.0★ rated by local customers" (about); thank-you page | **Needs confirmation.** Keep only if your Google Business Profile rating is 5.0; then link it (`GBP_URL`). If not, I'll replace it with "ACMA-registered local cabler" (same badge design). |
| "Same/next-day appointments may be available" | various | Hedged wording – fine |
| "Recent installs / Recent Projects / Jobs We've Completed" gallery headings | service pages, home | Fine if the photos are your own jobs (they appear to be) |
| Testimonials / reviews | – | None on the site (removed Nov 2026) |
| "Made in Australia" logo (`fop_made_in_australia…png`, unused) | not shown | Do **not** use unless you hold an Australian Made licence for a specific product – it is a certification trade mark |

## 8. Genuine installation photos
**Unused job photos (ready to use once you confirm details):**
| File | Shows | Recommended place |
|---|---|---|
| `butler installation.jpeg` | Antenna on a Colorbond roof in a newer estate, mast on a roof bracket | Antenna Butler page gallery (if it is Butler) or `antenna.html` |
| `Claremount Tv mount.png` | Large TV wall-mounted in a bright open-plan room, no visible cables | `tvmount.html` gallery (real TV photos are scarce: only one other room) |
| `starlink-installation-eglinton-wa-1.jpg` | Second angle of the Starlink dish on a Colorbond roof | Starlink Yanchep page (Eglinton is next door) if confirmed Eglinton |

**Duplicates to be aware of:** `home-wifi-upgrade.jpeg`, `Ruijie-home-Wifi.jpeg` and `wifi-installation-perth.jpg`
are the same ceiling access-point photo; `starlink-gen3-roof-install-perth.jpg` and `starlink-installation-eglinton-wa.jpg`
are the same dish photo; the two TV photos show the same room. Shown side by side they look like separate jobs –
new genuine photos (especially TV mounting, NBN, data cabling and Wi-Fi) are the biggest gap.

**Unused logos:** `reyee.png`, `unnamed.png` (Reyee logo), `ubiquiti_logo_png_(1).png`, `unifi (1).svg` – fine to
leave unused; brand logos only where you actually supply that brand.

## 9. Google Business Profile (GBP) – integration and enquiries
For local trades the map pack (GBP) usually produces more calls than the organic results below it.
1. **Link both ways.** Send me the GBP URL → `GBP_URL` in `_tools/build.py` adds a "Read our Google reviews" link
   to every footer and `sameAs` in the business schema. In GBP, set the website to
   `https://futureproofantenna.com.au/?utm_source=google&utm_medium=organic&utm_campaign=gbp` so GA4 can separate
   GBP visits from normal Google search (the canonical tag keeps SEO unaffected).
2. **Consistent details:** business name, phone `0493 819 163`, service-area business based in Alkimos, and the
   same service areas as the site (Alkimos, Butler, Jindalee, Clarkson, Ridgewood, Quinns Rocks, Mindarie,
   Eglinton, Yanchep, Two Rocks, Joondalup, Wanneroo – adjust to what you really cover). Hours identical everywhere.
3. **Categories & services:** primary category that matches most of your work (e.g. TV antenna installer /
   telecommunications contractor), secondary for the others; add each service with the same "from" prices as the site.
4. **Reviews:** ask every satisfied customer (QR code / short link on the invoice and in the follow-up text).
   Reply to every review. Once there are reviews, genuine ones can be quoted on the matching service/suburb page
   (exact wording, first name, link) – no review schema markup.
5. **Posts & photos:** each case study (template: `CASE-STUDY-TEMPLATE.md`) → one GBP post with 2–3 photos the same
   week it goes on the site.
6. **Measure:** GBP Performance (calls, website clicks, direction requests) monthly, alongside GA4.
7. **Citations:** same name/phone/area on Facebook, True Local, Yellow Pages, hipages, Oneflare, Word of Mouth.

## 10. GA4 – measuring enquiries by service and suburb
**What exists now (verified live 5 Dec 2026):**
| Event | When | Parameters | Service? | Suburb? |
|---|---|---|---|---|
| `generate_lead` | thank-you page after a genuine Formspree submission, once | `form_name`, `service` (form dropdown), `transaction_id` | ✅ from dropdown | ❌ (fires on thankyou.html, so the page is lost) |
| `click_to_call` | any phone link tap | `call_source`, `link_url`, `page_location` | via page URL | via page URL |
| `form_start` | first focus in a quote form | `form_name` | ❌ | ❌ |
Gaps: leads are not linked to the page they came from; the homepage form's free-text *Suburb* field is not reported
(correctly – it is user input); no custom dimensions are registered, so `service`/`call_source` are not reportable
in standard reports; key-event status for `generate_lead`/`click_to_call` should be checked in GA4.

**Recommended (small, testable change – needs your approval before I build it):**
1. Add `data-service` and `data-suburb` to each page's `<body>` (e.g. `tvmount` / `butler`; hubs = `all`).
2. `analytics.js` sends `page_service` and `page_suburb` with `click_to_call` and `form_start`, and stores the
   originating page with the pending lead so `generate_lead` also carries `lead_page`, `page_service`,
   `page_suburb` (plus the existing `service` dropdown value). No personal data (name, phone, email, address) is
   ever sent.
3. GA4 Admin → Custom definitions → event-scoped dimensions: `service`, `page_service`, `page_suburb`,
   `lead_page`, `call_source`, `form_name`. Admin → Events → mark `generate_lead` and `click_to_call` as key events.
4. Reports: Explore → Free form, rows `page_suburb` × `page_service`, values key events; plus landing page and
   session source (to see GBP via the UTM above vs organic).
5. Regression tests extended to check the new parameters (as for the existing GA4 checks).

Until then: GA4 → Reports → Engagement → Landing page, filtered to sessions with `generate_lead` or
`click_to_call`, gives an approximate per-page view; Explorations by `page_location` work for calls.

## 11. How changes will be made
Per phase: draft the new local sections from your material → you approve the wording → build with existing styles
(no new design) → images via `_tools/images.py` (WebP, sizes, lazy loading) → `check.py`, full `regress.py`,
Lighthouse before/after → commit → deploy only with your approval → request indexing in Search Console.

## Appendix A – original wording (restore only after confirmation)

| Photo | Original caption | Now | Pages |
|---|---|---|---|
| `tv-antenna-installation-perth-wa-1.jpg` | Butler roof rebuild | Antenna mast through a tile flashing kit | 3: antenna-installation-butler.html, antenna-installation-joondalup.html, antenna-installation-yanchep.html |
| `clarkson-antenna-installation.jpeg` | Clarkson tidy cabling &amp; re-termination | New mount &amp; re-termination | 3: antenna-installation-butler.html, antenna-installation-joondalup.html, antenna-installation-yanchep.html |
| `tv-antenna-installation-butler-wa.jpeg` | Butler re-mast + flashing | Antenna mast with roof flashing | 3: antenna-installation-butler.html, antenna-installation-joondalup.html, antenna-installation-yanchep.html |
| `tv-antenna-installation-perth-wa.jpeg` | Joondalup signal boost | Chimney-mounted antenna upgrade | 3: antenna-installation-butler.html, antenna-installation-joondalup.html, antenna-installation-yanchep.html |
| `tv-antenna-installation-perth-wa-1.jpg` | Mindarie salt-proof upgrade | Tiled-roof antenna install with flashing kit | 3: antenna-installation-butler.html, antenna-installation-joondalup.html, antenna-installation-yanchep.html |
| `clarkson-antenna-installation.jpeg` | Clarkson tidy cabling | Tidy antenna mount on a Colorbond roof | 3: antenna-installation-butler.html, antenna-installation-joondalup.html, antenna-installation-yanchep.html |
| `tv-antenna-installation-perth-wa-1.jpg` | Butler Antenna Upgrade And Tile Flashing Kit | Tiled-roof antenna upgrade and flashing kit | 1: antenna.html |
| `clarkson-antenna-installation.jpeg` | Clarkson antenna upgrade and new mount &amp; re-termination | Antenna upgrade, new mount &amp; re-termination | 1: antenna.html |
| `tv-antenna-installation-butler-wa.jpeg` | Eglington New Build | New-estate antenna installation | 1: antenna.html |
| `tv-antenna-installation-perth-wa-1.jpg` | Morley Antenna Upgrade with tile flashing kit | Antenna upgrade with tile flashing kit | 1: antenna.html |
| `clarkson-antenna-installation.jpeg` | Clarkson Antenna Upgrade And New Mount | Antenna upgrade and new mount | 1: antenna.html |
| `tv-antenna-installation-butler-wa.jpeg` | A TV antenna installation in Butler. | A TV antenna installation on a Colorbond roof. | 1: blog-tv-antenna-reception-perth-coastal-suburbs.html |
| `clarkson-antenna-installation.jpeg` | A Colorbond roof antenna installation in Clarkson. | A Colorbond roof antenna installation. | 1: blog-tv-antenna-reception-perth-coastal-suburbs.html |
| `home-wifi-upgrade.jpeg` | Neat cabinet layout with labelled patching and validated outlets. | A ceiling-mounted Wi-Fi access point. | 3: data-cabling-butler.html, data-cabling-joondalup.html, data-cabling-yanchep.html |
| `Ruijie-home-Wifi.jpeg` | Ruijie Wifi 6 access points installed. | Ruijie Wi-Fi 6 access point installed. | 1: datait.html |
| `home-wifi-upgrade.jpeg` | Real relocation handover with labelled patching and cleaner equipment layout. | Ceiling-mounted Wi-Fi access point for whole-home coverage. | 3: nbn-relocation-butler.html, nbn-relocation-joondalup.html, nbn-relocation-yanchep.html |
| `starlink-installation-eglinton-wa.jpg` | Structured cable route planning and safe external transitions. | Roof-mounted Starlink dish on a Colorbond roof. | 3: nbn-relocation-butler.html, nbn-relocation-joondalup.html, nbn-relocation-yanchep.html |
| `tv-antenna-installation-perth-wa-1.jpg` | On-site diagnostics and clean install workflow before relocation. | Roof work finished with a tile flashing kit. | 3: nbn-relocation-butler.html, nbn-relocation-joondalup.html, nbn-relocation-yanchep.html |
| `home-wifi-upgrade.jpeg` | Final handover with labelled cabling and improved home coverage. | A ceiling-mounted Wi-Fi access point. | 3: nbn-relocation-butler.html, nbn-relocation-joondalup.html, nbn-relocation-yanchep.html |
| `NBN-butler-rapair.jpg` | Before: NTD in garage + unstable mesh backhaul | Before: old phone wall socket with a plug-in filter and loose cable | 1: nbn.html |
| `NBN-butler-rapair-1.jpg` | After: Relocated to study, clean cabinet patching, stronger Wi-Fi and stable full-home coverage | After: new data wall plate with a neat cable finish | 1: nbn.html |
| `NBN-butler-rapair-1.jpg` | Structured cable route planning and safe external transitions. | Neat wall plate finish after internal cabling work. | 1: nbn.html |
| `starlink-gen3-roof-install-perth.jpg` | Single Story Tin mount in Eglinton, Clean and precise installation | Colorbond roof mount with a clean, precise finish. | 4: starlink-installation-butler.html, starlink-installation-joondalup.html, starlink-installation-yanchep.html… |
| `starlink-gen3-install-claremont.JPEG` | Claremont installation, alignment and speed validation. Achieving optimal performance. | Roof-mounted Starlink dish, aligned and speed-tested. | 4: starlink-installation-butler.html, starlink-installation-joondalup.html, starlink-installation-yanchep.html… |
| `starlink-gen3-install-claremont.JPEG` | Claremont setup with clean integration into the existing home network. | Starlink dish on a raised roof mount. | 1: starlink.html |
| `tv-wall-mount-perth.1.jpeg` | Theatre install with clean alignment | Level, centred TV install | 3: tv-wall-mounting-butler.html, tv-wall-mounting-joondalup.html, tv-wall-mounting-yanchep.html |
| `tv-wall-mount-perth.jpeg` | Double brick lounge install in Butler | Lounge TV install with a level, clean finish | 1: tv-wall-mounting-butler.html |
| `tv-wall-mount-perth.1.jpeg` | Ridgewood bedroom wall mount + tidy device setup | Living room wall mount with soundbar and tidy device setup | 1: tv-wall-mounting-butler.html |
| `tv-antenna-installation-butler-wa.jpeg` | Butler on-site precision fitting and levelling | We also install and repair TV antennas. | 1: tv-wall-mounting-butler.html |
| `tv-wall-mount-perth.jpeg` | Double brick lounge install in Joondalup | Lounge TV install with a level, clean finish | 1: tv-wall-mounting-joondalup.html |
| `tv-wall-mount-perth.1.jpeg` | Currambine bedroom wall mount + tidy device setup | Living room wall mount with soundbar and tidy device setup | 1: tv-wall-mounting-joondalup.html |
| `tv-antenna-installation-butler-wa.jpeg` | Joondalup on-site precision fitting and levelling | We also install and repair TV antennas. | 1: tv-wall-mounting-joondalup.html |
| `tv-wall-mount-perth.jpeg` | Double brick lounge install in Yanchep | Lounge TV install with a level, clean finish | 1: tv-wall-mounting-yanchep.html |
| `tv-wall-mount-perth.1.jpeg` | Two Rocks bedroom wall mount + tidy device setup | Living room wall mount with soundbar and tidy device setup | 1: tv-wall-mounting-yanchep.html |
| `tv-antenna-installation-butler-wa.jpeg` | Yanchep on-site precision fitting and levelling | We also install and repair TV antennas. | 1: tv-wall-mounting-yanchep.html |
| `tv-wall-mount-perth.jpeg` | Double brick lounge install with hidden cable finish and soundbar setup | Living room TV install with hidden cable finish and soundbar setup | 1: tvmount.html |

Job stories (original → now): "Recent Result • NBN box relocation / Butler / Joondalup / Yanchep" → "Typical job • NBN box relocation";
"Recent result • Butler home office / Joondalup office fitout / Yanchep home network" → "Typical job • Home office / Office fitout / Home network";
datait.html "Recent result • Joondalup office" → "Typical job • Wi-Fi upgrade". Home page job cards: "Eglinton, WA" (×2) and "Yanchep, WA" → "Perth, WA".
NBN hub: "Before: NTD in garage + unstable mesh backhaul" / "After: Relocated to study…" photo captions → describe the photos (old phone socket with filter / new data wall plate).
Alt text that named suburbs or described a technician who is not in the photo was rewritten to describe the photo.
