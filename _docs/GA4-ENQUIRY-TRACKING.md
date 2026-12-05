# GA4 enquiry tracking by service, suburb and landing page (Dec 2026)

GA4 property: **G-H5PS6H8108**. Code: `analytics.js` (events) and `_tools/build.py` (page labels on `<body>`).
Tests: `_tools/regress.py` (GA4 section) checks every parameter below on each run.

## 1. What is sent

| Event | When | Parameters |
|---|---|---|
| `click_to_call` | a phone link is tapped/clicked (intent, not a completed call) | `call_source`, `link_url`, `page_location` + **context** |
| `form_start` | first interaction with a quote form | `form_name` + **context** |
| `generate_lead` | thank-you page, once, only after a genuine form submission | `form_name`, `service`, `transaction_id`, `lead_page` + **context** |
| `gbp_link_click` | footer "Read our Google reviews" link (only once the profile URL is added – section 6) | `link_text` + **context** |

**Context parameters** (on all four events):

| Parameter | Meaning | Example values |
|---|---|---|
| `page_type` | kind of page the visitor acted on | `home`, `service`, `suburb`, `blog_post`, `blog_index`, `quote`, `about` |
| `page_service` | service of that page | `antenna`, `tv_mounting`, `starlink`, `nbn`, `wifi`, `data_cabling`, `cctv` (blog only), `general` |
| `page_suburb` | suburb of that page | `butler`, `joondalup`, `yanchep`, `none` (non-suburb pages) |
| `entry_page` | the landing (first) page of the visit, path only | `/tv-wall-mounting-butler.html` |
| `entry_service` / `entry_suburb` | service / suburb of that landing page | `tv_mounting` / `butler` |

For `generate_lead`, `page_*` and `lead_page` describe the page whose form was **sent** (e.g. `/quote.html`), not
the thank-you page. `service` is the option chosen in the form's Service dropdown.

**Landing page retention.** The landing page is remembered in the visitor's browser (`localStorage` key
`fp_landing`, falling back to the current tab if storage is blocked) and replaced after 30 minutes without a page
view – the same inactivity rule GA4 uses for sessions. So a visitor who lands on the Butler TV page, reads the TV
hub, and then sends the quote form is recorded as `entry_page = /tv-wall-mounting-butler.html`,
`lead_page = /quote.html`. Limits: a different browser/device, cleared storage, or returning after more than
30 minutes starts a new landing page.

**Privacy.** Only fixed page labels (set by `build.py` from the file name) and page paths without query strings
are added. Nothing typed into a form is sent except the Service dropdown choice (a fixed list): name, phone,
email, address, suburb and message fields are never sent. The regression suite fails if any typed test value
appears in the GA4 data. The forms post to Formspree (POST), so no form data appears in page URLs either.
Note: suburb reporting comes from the **page** a visitor used; the suburb a customer types in the form is
deliberately not sent to Google. GA4's own "City" dimension is IP-based and not suburb-accurate.

## 2. GA4 setup (once, ~10 minutes) – Admin (gear icon, bottom left)

### 2a. Custom dimensions
Admin → *Data display* → **Custom definitions** → **Create custom dimension**. Scope **Event** for every row.
Type the event parameter exactly as shown.

| Dimension name | Event parameter |
|---|---|
| Page type | `page_type` |
| Page service | `page_service` |
| Page suburb | `page_suburb` |
| Entry page | `entry_page` |
| Entry service | `entry_service` |
| Entry suburb | `entry_suburb` |
| Lead page | `lead_page` |
| Service requested | `service` |
| Form name | `form_name` |
| Call source | `call_source` |

Custom dimensions only collect data **from the day they are created** (not retroactively) and take 24–48 hours to
appear in reports.

### 2b. Key events
Admin → *Data display* → **Events** (or **Key events**). Make sure **`generate_lead`** is marked as a key event.
Optionally also mark **`click_to_call`** – keep in mind it counts taps on a phone link, not answered calls.
(Events appear in the list after they have fired at least once.)

### 2c. Data retention
Admin → *Data collection and modification* → **Data retention** → Event data retention **14 months**
(default is 2 months, which limits Explorations to 2 months of history).

### 2d. Check it works (DebugView)
Open `https://futureproofantenna.com.au/tv-wall-mounting-butler.html?fp_test=1` (test mode for this tab), tap a
phone number, click into the quote form. In Admin → **DebugView**, the events show the parameters above.
To test a full enquiry, submit the form in test mode – the email is labelled "TEST enquiry – please ignore".
Close the tab (or open any page with `?fp_test=0`) to leave test mode.

## 3. Reports

**Quick view (no setup beyond 2a):** Reports → *Engagement* → **Events** → click `generate_lead` (or
`click_to_call`). Cards for the custom dimensions (Page service, Entry page, …) appear on the event page.

**Enquiries by service and suburb (Exploration):** Explore → **Free form**, then:
- Dimensions: Event name, Page service, Page suburb, Entry page, Entry service, Entry suburb, Service requested,
  Session source / medium, Session campaign.
- Metrics: Event count (and Key events).
- Filter: *Event name* exactly matches `generate_lead` (duplicate the tab for `click_to_call`).
- Suggested tabs:
  1. **Leads by landing page:** rows Entry page; values Event count.
  2. **Leads by suburb × service:** rows Entry suburb, columns Entry service.
  3. **What customers asked for:** rows Service requested, columns Entry service.
  4. **Calls by page:** event `click_to_call`, rows Page suburb + Page service, columns Call source.
  5. **Google Business Profile:** rows Session campaign (look for `gbp`) – see section 6.

How to read it: *Entry …* answers "which page brought the customer in"; *Page …* answers "where were they when
they called / started the form". For organic SEO decisions use **Entry page / Entry suburb**.

Volumes will be small; review monthly or quarterly rather than weekly. `entry_page = (unknown)` means the visit
started before storage was available (e.g. blocked storage) – it should be rare.

## 4. Event names and values to keep stable
Don't rename these parameters or values without updating the GA4 custom dimensions and `_tools/regress.py`.
New suburb pages get their labels automatically from `SUBURBS` / `SUBURB_SERVICES` in `_tools/build.py`; a new
blog post needs an entry in `BLOG_SERVICE` (otherwise it is labelled `other` / `general`).

## 5. What is not measured
- Phone calls themselves (only taps on a phone link). Calls from the Google Business Profile "Call" button are
  reported inside the Business Profile (Performance → Calls), not in GA4.
- Desktop visitors who dial the number manually.
- Enquiries by email/Facebook.
Ask customers "How did you find us?" on the call for a rough cross-check.

## 6. Google Business Profile integration (pending: profile URL)
Prepared in the code; nothing shows until the URL is added.

When the profile URL is available (Business Profile → *Share profile* → copy link):
1. Put it in `GBP_URL` at the top of `_tools/build.py`, run `python3 _tools/build.py`.
   This adds "Read our Google reviews" to every page footer (tracked as `gbp_link_click`) and the profile to the
   LocalBusiness `sameAs` structured data. No star ratings or review markup are added (Google does not allow
   self-serving review markup for a business's own site).
2. `_tools/check.py`, `_tools/regress.py`, deploy as usual.
3. In the Business Profile, set:
   - **Website:** `https://futureproofantenna.com.au/?utm_source=google&utm_medium=organic&utm_campaign=gbp`
   - **Appointment / quote link (if offered):**
     `https://futureproofantenna.com.au/quote.html?utm_source=google&utm_medium=organic&utm_campaign=gbp_quote`
   The tags let GA4 separate profile visits from normal Google search (Session campaign = `gbp` / `gbp_quote`),
   while keeping them in the Organic Search channel. The page canonical tags stop the tagged URLs being indexed
   separately. `entry_page` stores the path only, so these show as `/index.html` / `/quote.html` with campaign `gbp`.
4. Keep name, phone (0493 819 163), service areas and hours identical on the website, profile and Facebook.
5. Monthly: Business Profile → *Performance* (calls, website clicks, direction requests) next to the GA4
   Exploration tab 5.

Further profile actions (reviews, photos, posts using `_docs/CASE-STUDY-TEMPLATE.md`): `_docs/LOCAL-SEO-STRATEGY.md`
section 9.
