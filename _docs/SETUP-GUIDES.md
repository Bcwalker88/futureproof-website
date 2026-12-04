# Setup guides (owner actions)

Four one-off setups. None of them change the live website until you merge and deploy.

---

## 1. Automatic NAS backups (secure, least privilege)

The server already keeps versioned snapshots every 6 hours in `~/backups/futureproof-website/`.
These steps let it also copy each snapshot to the UGREEN NAS. The script **never deletes anything on the NAS**.

### On the UGREEN NAS (UGOS web UI)
1. **Create a dedicated user**: *Control Panel → User* → create `fp-backup` with a long random password
   (password manager). Not an administrator. Deny access to every shared folder by default.
2. **Create a dedicated shared folder**: *Shared Folders* → create `fp-backups`. Give `fp-backup`
   **Read/Write** and nobody else (except your admin account). This keeps the backup account away from
   your personal files.
3. **Enable protection against accidental or malicious deletion** on `fp-backups`: turn on the recycle bin
   and scheduled **snapshots** for the folder (e.g. daily, keep 30). Even if the backup credentials were
   misused, snapshots let you roll back.
4. Make sure **SMB** is enabled and set the minimum protocol to **SMB3**.

### On the Home AI server (SSH as brnadon)
```bash
mkdir -p ~/.config/futureproof-backup && chmod 700 ~/.config/futureproof-backup
# credentials file - readable only by you
install -m 600 /dev/null ~/.config/futureproof-backup/nas.cred
nano ~/.config/futureproof-backup/nas.cred
```
Contents (replace the password):
```
username=fp-backup
password=YOUR-LONG-RANDOM-PASSWORD
domain=WORKGROUP
```
Point the script at the dedicated share:
```bash
cat > ~/.config/futureproof-backup/nas.conf <<'EOF'
NAS_SHARE="//192.168.10.68/fp-backups"
NAS_DIR="server-snapshots"
EOF
chmod 600 ~/.config/futureproof-backup/nas.conf
```
Test, then run one real backup:
```bash
~/Development/futureproof-tools/futureproof-backup.sh --test-nas      # expect: NAS TEST OK
FORCE=1 ~/Development/futureproof-tools/futureproof-backup.sh          # expect: uploaded <timestamp> to NAS
tail -5 ~/backups/futureproof-website/backup.log
systemctl --user list-timers futureproof-backup.timer                  # next scheduled run
```
**Restore:** copy a snapshot folder back, then `git clone repo.bundle restored` and
`tar -xzf worktree.tar.gz` (verify first with `sha256sum -c SHA256SUMS`).

> Never put the NAS password in the website repository; it is public on GitHub.

---

## 2. Google Business Profile (GBP)

1. Sign in at **business.google.com** and open your profile.
2. Check it matches the website exactly:
   - Name: **Future Proof Antenna & Cabling Services**
   - Phone: **0493 819 163**
   - Website: `https://futureproofantenna.com.au/?utm_source=google&utm_medium=organic&utm_campaign=gbp`
     (the tags let GA4 show visits that came from your profile)
   - Service-area business based in **Alkimos**; service areas matching the website
     (Alkimos, Butler, Clarkson, Eglinton, Jindalee, Joondalup, Mindarie, Quinns Rocks, Ridgewood,
     Two Rocks, Wanneroo, Yanchep)
   - Categories and services that match the six service pages.
3. Get the **profile link**: open the profile in Google Maps → **Share** → **Copy link**
   (looks like `https://maps.app.goo.gl/...`), or in Business Profile → *Read reviews* / *Ask for reviews*.
4. Send me the link (or set it yourself): in `_tools/build.py` set `GBP_URL = "https://..."`, then run
   `python3 _tools/build.py` and `python3 _tools/check.py`. Every footer gains "Read our Google reviews"
   and the business schema gains a `sameAs` link to the profile, which backs up the 5-star wording.
5. To add genuine testimonials later: copy the exact wording and reviewer's first name from a public
   Google review, and keep the link to the review.

---

## 3. GA4 key events

The site now sends these GA4 events: `generate_lead` (a genuine quote submission, once, on the thank-you
page), `click_to_call` (phone link tapped: **intent, not a completed call**) and `form_start`.

1. Deploy first; events appear in GA4 within about 24 hours of real traffic.
2. **Verify now with test mode:** on your phone using **mobile data** (your home network blocks
   googletagmanager.com), open `https://futureproofantenna.com.au/?fp_test=1`, tap a phone link (cancel the
   call) and browse. In GA4 open *Admin → DebugView* to see the events.
3. **Mark key events:** *Admin → Data display → Key events → New key event* → enter `generate_lead` → Save.
   Repeat for `click_to_call`. (Don't mark `form_start`; it's a funnel step.)
4. **Only if paid Google Ads campaigns restart** (the site's Ads tag was removed on 2026-12-04): link GA4 to
   Google Ads (*Admin → Product links → Google Ads links → Link*) and import `generate_lead` as the **Primary**
   conversion; import `click_to_call` as **Secondary** (observation only). In the Ads account, remove or set to
   Secondary the old website lead conversion `AW-17678695746/zHiCCMWq1LQbEML67e1B`, which no longer receives data.

---

## 4. Google Ads completed-call tracking (not in use)

**Not applicable since 2026-12-04:** the Google Ads tag was removed from the site (no paid campaigns). Kept for
reference only; it would require re-adding the Ads tag (revert the removal commit) and a `CALL_CONVERSION`
setting in `analytics.js`.

Phone-link taps show intent. Completed calls (e.g. calls longer than 60 seconds) need Google's call tracking:

1. Google Ads → **Goals → Conversions → Summary → + New conversion action → Phone calls →
   "Calls to a phone number on your website"**.
2. Settings: name `Calls from website`; value (optional); **Count: One**; **call length: 60 seconds**
   (or what you consider a genuine enquiry); choose a click-through window.
3. Make sure **Call reporting** is on: *Admin → Account settings → Call reporting*.
4. On the tag setup screen choose **Use Google tag**. Google shows a line like
   `gtag('config', 'AW-17678695746/AbCdEfGh...', {'phone_conversion_number': '0493 819 163'});`
5. Send me the **label** (the part after `AW-17678695746/`) or set it in `analytics.js`:
   `CALL_CONVERSION: 'AW-17678695746/AbCdEfGh...'`. The number format must match the site's
   `0493 819 163`. Visitors from your ads then see a Google forwarding number, and calls longer than
   your threshold are recorded as conversions.
6. **Test:** open `https://futureproofantenna.com.au/#google-wcc-debug` to force the forwarding-number
   display, then check the conversion action status after a day or two.
7. For calls straight from ads (call assets), set up *Calls from ads* separately in Ads.
