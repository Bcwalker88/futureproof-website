# Deployment plan: dev/audit-improvements-2026-11 → live site

**Status (2026-11-26):** ready, **not deployed**. GitHub `main` = `0c4f8bd` (live since 14 Nov 2026).
Deployment is a **normal fast-forward push** (no force-push, no history rewrite, no hosting/DNS/email change).
GitHub Pages rebuilds the site from `main` automatically, usually within 1–2 minutes.

## What changes on the live site
`git diff --stat 0c4f8bd dev/audit-improvements-2026-11`: 188 files (+8.5k / −2.8k lines). In summary:
- All 29 existing pages updated: shared header/footer, accessibility fixes, performance (WebP images,
  sizes, no render-blocking fonts), corrected schema, tracking (`analytics.js`), unverifiable claims removed,
  Starlink "from $399"; `blog.html` rewritten as an index of guides.
- New: 7 blog guides, `404.html`, `wifi.html` (legacy redirect), `robots.txt`; sitemap updated.
- Images: every photo replaced by a metadata-free version (**no GPS**) plus WebP sizes; duplicate `Images/` folder removed.
- Not published (Jekyll skips `_` folders): `_tools/`, `_docs/`, `_partials/`.

## Backups (verified 2026-11-26, SHA-256 checked on the NAS)
`\\192.168.10.68\personal_folder\Brandon One Drive\Future Proof Cabling Backups\`
- `github-mirror\20261126T104111Z\github-mirror.bundle`: exact copy of GitHub (live site source, `0c4f8bd`).
- `server-snapshots\20261126T104111Z\`: dev repo (all branches) + working tree.
- `2026-11-26_pre-migration\`: original NAS working copy (incl. uncommitted `quote.html` change).
A fresh snapshot is taken again in step 3 below.

## One-time: give the server permission to push (least privilege)
**Server side done 2026-11-26:** key `~/.ssh/id_ed25519_github_fp` generated, `github-fp` SSH host added,
github.com host key verified against GitHub's published fingerprint, push URL of `origin` set to
`git@github-fp:Bcwalker88/futureproof-website.git` (fetch stays HTTPS). **Remaining: add the public key in
GitHub** (Settings → Deploy keys → Add deploy key, tick *Allow write access*) and run `ssh -T git@github-fp`.
For reference, the commands used were:
```bash
ssh-keygen -t ed25519 -f ~/.ssh/id_ed25519_github_fp -N "" -C "home-ai futureproof-website deploy"
cat ~/.ssh/id_ed25519_github_fp.pub
cat >> ~/.ssh/config <<'EOF'
Host github-fp
  HostName github.com
  User git
  IdentityFile ~/.ssh/id_ed25519_github_fp
  IdentitiesOnly yes
EOF
```
GitHub → repository **Settings → Deploy keys → Add deploy key** → paste the `.pub` line, tick
**Allow write access** → Add. Then:
```bash
cd ~/Development/futureproof-website
git remote set-url --push origin git@github-fp:Bcwalker88/futureproof-website.git
ssh -T git@github-fp        # expect: "Hi Bcwalker88/futureproof-website! You've successfully authenticated"
```
(You can delete the deploy key in GitHub at any time to revoke access.)

## Deployment (APPROVAL: deploy)
```bash
cd ~/Development/futureproof-website
git fetch origin
git status -sb                                   # clean, on dev/audit-improvements-2026-11
test "$(git rev-parse origin/main)" = 0c4f8bda44e6aa5307751ff06a927a43fb2cf660 && echo "GitHub unchanged"
python3 _tools/build.py --check && ~/Development/.venv-futureproof/bin/python _tools/check.py
FORCE=1 ~/Development/futureproof-tools/futureproof-backup.sh       # step 3: fresh snapshot
git tag -a pre-deploy-2026-11 0c4f8bd -m "Live site before audit deploy"   # local only, not pushed
git checkout main && git merge --ff-only dev/audit-improvements-2026-11
git push origin main                             # normal push (NOT --force)
```
If `test` prints nothing, GitHub changed since testing: stop and re-check before merging.

## Verify (about 2–10 minutes after the push)
1. GitHub → **Actions** → "pages build and deployment" is green.
2. `python3 _tools/postdeploy_verify.py` → `RESULT: PASS` (every published file on the live site is
   byte-for-byte the tested file, including the GPS-free images; legacy URL, 404 page and private folders
   checked). Pages caches for up to 10 minutes: if a few files differ, wait and re-run.
3. Live form test Step B (`_docs/LIVE-FORM-TEST-PLAN.md`): phone on mobile data, `quote.html?fp_test=1`.
4. Spot-check on your phone: home page, menu, a service page, quote form, call button.

## Rollback (normal push, no force; rehearsed 2026-11-26: restores `0c4f8bd` exactly)
```bash
cd ~/Development/futureproof-website && git checkout main
git restore --source=0c4f8bd --staged --worktree :/
git commit -m "Rollback: restore live site as of 14 Nov 2026 (0c4f8bd)"
git push origin main
```
Note: rolling back re-publishes the original photos **with GPS**. Prefer fixing forward; to undo a single
change, `git revert <commit>` and push. The dev work remains on the branch and in the backups.
After the history rewrite (separate procedure), `0c4f8bd` no longer exists: use its rewritten ID from
`.git/filter-repo/commit-map` in the rewrite clone (or the tag re-created there).

## Not part of this deployment
Git history rewrite / force-push (see `GPS-HISTORY-REMEDIATION.md`, separate approval), hosting, DNS, email.
