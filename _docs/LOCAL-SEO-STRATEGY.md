# Local SEO strategy – suburb pages (Dec 2026)

Status: **recommendations only – no content changes made yet.** Replaces the shorter `LOCAL-SEO-CONTENT-BRIEF.md`.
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

## 2. Accuracy problems to fix first (need a quick answer from you)
These are on the live site now and conflict with the "nothing invented" rule:

| Page(s) | Problem | What I need |
|---|---|---|
| TV wall mounting Butler / Joondalup / Yanchep | Same photo captioned "Double brick lounge install in **Butler**" / "…in **Joondalup**" / "…in **Yanchep**"; another captioned Ridgewood / Currambine / Two Rocks; a third "Butler / Joondalup / Yanchep on-site precision fitting" | Where was each photo actually taken? Until then I recommend neutral captions without a suburb |
| Data cabling Butler / Joondalup / Yanchep | "Recent result • Butler home office / Joondalup office fitout / Yanchep home network" with before/works/after | Are these three real jobs in those suburbs? If not, reword as typical examples |
| Antenna suburb pages | Captions "Butler roof rebuild", "Mindarie salt-proof upgrade", "Clarkson tidy cabling", "Butler re-mast + flashing" (same on all three pages) | Confirm these are real jobs in those suburbs |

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
| 1 | Fix section 2 captions (all suburbs) | Remove inaccurate local claims |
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

## 7. Biggest opportunities for rankings and enquiries (beyond the suburb pages)
1. **Google Business Profile** – for local trades, the map pack usually brings more enquiries than organic
   results. Link it from the site, keep name/phone/service areas identical, post job photos, and ask every
   happy customer for a review (a short link/QR on the invoice). Reviews can then be quoted on the site.
2. **Real photos everywhere** – the site already has ~20 genuine job photos; using them with true captions on the
   matching suburb pages is the quickest genuine uniqueness win.
3. **Blog guides → suburb pages** – 6 of the 7 guides already link to their suburb pages (CCTV has no suburb pages); future guides answering real
   customer questions (e.g. a specific local signal problem you fix often) add authority.
4. **Measure enquiries by page** – mark `generate_lead` and `click_to_call` as key events in GA4 (if not yet),
   then compare landing pages monthly. Optional later: pre-select the service on the quote form when a visitor
   comes from a service/suburb page (small functional change, would be tested and approved separately).
5. **Citations** – same business name, phone and area on Facebook, Yellow Pages/True Local, hipages etc.
   (owner task, no site change).

## 8. How changes will be made
Per phase: draft the new local sections from your material → you approve the wording → build with existing styles
(no new design) → images via `_tools/images.py` (WebP, sizes, lazy loading) → `check.py`, full `regress.py`,
Lighthouse before/after → commit → deploy only with your approval → request indexing in Search Console.
