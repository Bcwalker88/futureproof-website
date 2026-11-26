# Customer GPS metadata in public GitHub history: findings and remediation plan

**Status:** investigation and dry run complete. **No history has been rewritten or force-pushed.**
Every step marked APPROVAL needs your explicit go-ahead.

## Findings (scanned 2026-11-26, full mirror of github.com/Bcwalker88/futureproof-website)
- 27 image files in history; **12 contain GPS coordinates** (8 distinct locations, job sites / customer
  properties), with phone model and date. All are reachable from `main` (the only branch).
- Repository is **public**: 0 forks, 0 pull requests, 0 stars/watchers. GitHub Pages requires public on
  the free plan.
- The **live website currently serves these photos with GPS** until the dev branch is deployed.
- Dev branch `dev/audit-improvements-2026-11` replaces all images with metadata-free versions, but the old
  files remain in git history and are downloadable from GitHub until the history is rewritten.
- Private copies containing the originals: the NAS working copy, NAS backup bundles, server backup snapshots
  and the server repo's history.

## Dry run (done, throwaway copy in /tmp, never pushed)
- `git-filter-repo` rewrote the 12 files with EXIF/XMP/MPF segments removed **losslessly** (pixels untouched).
- Re-scan of rewritten history: **0 files with GPS**. File lists identical (98 files at HEAD); images decode.
- All commit IDs change (e.g. main 0c4f8bd -> 7e25472). filter-repo removed the origin remote, so the copy
  can't be pushed by accident.
- Caveat: removing EXIF also removes the rotation tag, so some original phone photos would display
  **sideways** if the rewritten `main` were deployed on its own. That's why step 4 deploys it together
  with the dev branch (correctly rotated images).

## Remediation plan
1. **Deploy the dev branch (APPROVAL: deploy).** Stops the live site serving GPS photos. Can happen on its
   own, before any history rewrite.
2. **Freeze:** make no other pushes during the change. Note every clone (NAS working copy, home-ai, any other PC).
3. **Backup:** fresh `git bundle --all` of GitHub and the server repo, kept privately (NAS).
4. **Rewrite (APPROVAL: history rewrite + force-push).** On home-ai, in a fresh clone that contains `main`
   and the dev branch:
   `_tools/gps_history.py <repo>` (writes the blob list), then `_tools/strip_history.py` inside that repo,
   re-run `_tools/gps_history.py` (must report 0), run `_tools/check.py` and the regression suite, merge the dev branch,
   then `git push --force-with-lease origin main`. This is a single deploy event.
5. **Ask GitHub Support to purge cached views and unreachable objects** (old commit IDs stay viewable by
   direct URL until GitHub garbage-collects them): support.github.com → "Remove sensitive data" → list
   the repository and the old commit IDs (`0c4f8bd…` and earlier).
6. **Replace old clones:** re-clone on home-ai and archive the NAS working copy. Old clones and backup
   bundles still contain the originals; keep them private (or delete them once you're satisfied).
7. **Search engines:** after deployment the same image URLs serve metadata-free files. Removed `Images/…`
   URLs return 404. If Google Images shows an old copy, use Search Console → *Removals → Outdated content*.
8. **Prevention (already in place):** `_tools/images.py` strips metadata for every new photo and
   `_tools/check.py` fails if any image contains EXIF.

## Risks / trade-offs
- Commit IDs change; any links to specific commits break (none known).
- Anyone who already cloned the public repo keeps the originals (no forks; clones can't be known).
- Rewriting history doesn't affect hosting, DNS or email.
