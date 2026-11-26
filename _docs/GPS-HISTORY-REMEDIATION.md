# Customer GPS metadata in public GitHub history: findings and remediation procedure

**Status:** investigation and two rehearsals complete. **No history has been rewritten or force-pushed.**
This procedure needs its own explicit approval, separate from the deployment approval.

## Findings (re-scanned 2026-11-26 from a fresh mirror of github.com/Bcwalker88/futureproof-website)
- 62 commits on `main` (the only branch). **12 image files in history contain GPS coordinates**
  (8 distinct locations: job sites / customer properties) plus phone model and date. 9 commits add or
  change them; every commit since 2026-02-06 (`2b964e9`) contains at least one.
- Repository is public: 0 forks, 0 pull requests, 0 stars/watchers.
- **Current files on the dev branch: 100 images, 0 with GPS, 0 with any EXIF/XMP** (verified 2026-11-26).
- The live site keeps serving the GPS photos **until the deployment** (`DEPLOYMENT-PLAN.md`).

## Order: deploy first, rewrite second (rehearsed 2026-11-26)
Rehearsal on a throwaway copy in the post-deploy state (`main` = dev branch): the rewrite changed 12 blobs,
the re-scan found **0 GPS**, and the website files at the new `main` were **byte-for-byte identical**
(same git tree) to the deployed ones. So, done after deployment, the rewrite changes nothing on the live
site and the earlier "sideways photo" caveat no longer applies. Commit IDs all change (e.g. 67f214b → 21148bd).

## Backups (verified on the NAS, SHA-256 OK)
- `Future Proof Cabling Backups\github-mirror\20261126T104111Z\github-mirror.bundle`: GitHub before any change.
- `Future Proof Cabling Backups\server-snapshots\20261126T104111Z\`: dev repository and working tree.
- Step 2 below takes a second mirror bundle on the day (post-deploy).
These backups contain the original photos: keep them private.

## Procedure (APPROVAL: history rewrite + force-push), on the Home AI server
Prerequisites: deployment done and verified; deploy key with write access (see `DEPLOYMENT-PLAN.md`);
no other pushes while this runs.
```bash
# 1. fresh working clone of GitHub
W=~/Development/fp-history-rewrite; rm -rf "$W"
git clone git@github-fp:Bcwalker88/futureproof-website.git "$W" && cd "$W"
OLD=$(git rev-parse main); OLDTREE=$(git rev-parse main^{tree}); echo "$OLD" > ~/fp-old-main.txt
# 2. backup of GitHub as it is right now
TS=$(date -u +%Y%m%dT%H%M%SZ); mkdir -p ~/backups/github-mirror/$TS
git bundle create ~/backups/github-mirror/$TS/github-mirror.bundle --all && git bundle verify ~/backups/github-mirror/$TS/github-mirror.bundle
# 3. scan (expect 12) -> rewrite -> re-scan (must be 0)
PY=~/Development/.venv-futureproof/bin/python; T=~/Development/futureproof-website/_tools
$PY $T/gps_history.py "$W"                      # writes /tmp/gps_blobs.json
$PY $T/strip_history.py                          # expect "blobs rewritten: 12"
$PY $T/gps_history.py "$W"                       # MUST report "with GPS coordinates: 0"
test "$(git rev-parse main^{tree})" = "$OLDTREE" && echo "WEBSITE FILES UNCHANGED"   # MUST print
# 4. force-push, only if both checks above passed
git remote add origin git@github-fp:Bcwalker88/futureproof-website.git
git push --force-with-lease=main:$OLD origin main
# 5. verify GitHub
cd /tmp && rm -rf fp-verify && git clone -q https://github.com/Bcwalker88/futureproof-website.git fp-verify
$PY $T/gps_history.py /tmp/fp-verify             # expect 0
cd ~/Development/futureproof-website && python3 _tools/postdeploy_verify.py   # live site unchanged: PASS
```
`--force-with-lease` refuses to overwrite if anyone pushed since step 1.

## After the force-push
6. **Replace old clones** (they still contain the GPS photos and would re-introduce them if pushed):
   - Home AI: `cd ~/Development/futureproof-website && git fetch origin && git checkout main && git reset --hard origin/main && git branch -D dev/audit-improvements-2026-11 && git tag -d pre-deploy-2026-11`
     (keep `pre-deploy` only if you re-create it from `.git/filter-repo/commit-map` in the rewrite clone).
   - NAS working copy: rename the folder to `Future Proof Cabling (old history - do not push)`, then
     re-clone if you still want a copy there. **Never push from an old clone.**
7. **GitHub Support** (support.github.com → *Contact us* → "Remove sensitive data / cached views"). Message:
   > Repository: github.com/Bcwalker88/futureproof-website (public, no forks, no pull requests).
   > I have rewritten history with git-filter-repo to remove photos containing location metadata.
   > Please remove cached views and run garbage collection so the old, now-unreferenced commits and
   > blobs are no longer accessible. The previous head of main was `<contents of ~/fp-old-main.txt>`;
   > all 62 commits reachable from it are affected.
8. **Search engines:** the image URLs on the live site already serve clean files after deployment.
   If Google Images shows an outdated copy: Search Console → *Removals → Outdated content*.
9. **Prevention (already in place):** `_tools/images.py` strips metadata from new photos and
   `_tools/check.py` fails if any image contains EXIF.

## If something goes wrong
- Step 3 check fails: stop. Nothing has been pushed; delete `$W`.
- After the push, GitHub shows a problem: the old history can be restored from the step-2 bundle
  (`git clone <bundle>` then force-push). This re-exposes the GPS data, so only for a genuine fault.
- The live site is unaffected by the rewrite (identical files); `DEPLOYMENT-PLAN.md` has the site rollback.

## Risks / trade-offs
- Commit IDs change; links to specific old commits break (none known).
- Anyone who already cloned the public repo keeps the originals (no forks; clones can't be known).
- No effect on hosting, DNS or email.
