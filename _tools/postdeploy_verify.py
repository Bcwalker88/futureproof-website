#!/usr/bin/env python3
"""Post-deploy verification (read-only, stdlib only).

Downloads every published file of the current commit from the live site and compares it byte-for-byte with
the repository, so a PASS proves the live site serves exactly the tested files (including the metadata-free
images). Also checks legacy URLs and the 404 page.

  python3 _tools/postdeploy_verify.py                    # against https://futureproofantenna.com.au/
  python3 _tools/postdeploy_verify.py --base http://127.0.0.1:8765/

GitHub Pages caches for up to 10 minutes: if only a few files differ right after a deploy, wait and re-run.
"""
import argparse, hashlib, subprocess, sys, time, urllib.error, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor

ap = argparse.ArgumentParser()
ap.add_argument("--base", default="https://futureproofantenna.com.au/")
a = ap.parse_args()
base = a.base.rstrip("/") + "/"
files = [f for f in subprocess.check_output(["git", "ls-files", "-z"], text=True).split("\0") if f
         and not f.startswith(("_", ".")) and f != "CNAME"]

def get(path):
    url = base + urllib.parse.quote(path) + ("" if path.endswith("/") else f"?v={int(time.time())}")
    req = urllib.request.Request(url, headers={"User-Agent": "postdeploy-verify", "Cache-Control": "no-cache"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, r.read(), r.geturl()
    except urllib.error.HTTPError as e:
        return e.code, e.read(), url
    except Exception as e:
        return 0, str(e).encode(), url

def check(path):
    status, body, _ = get(path)
    local = open(path, "rb").read()
    if status != 200:
        return path, f"HTTP {status}"
    if hashlib.sha256(body).digest() != hashlib.sha256(local).digest():
        return path, "content differs from repository"
    return path, None

with ThreadPoolExecutor(8) as ex:
    results = list(ex.map(check, files))
bad = [(p, e) for p, e in results if e]
print(f"published files compared: {len(files)}  identical: {len(files) - len(bad)}  different/missing: {len(bad)}")
for p, e in bad[:40]:
    print(f"  {e:34s} {p}")

extra = []
s, body, _ = get("this-page-does-not-exist-123.html")
extra.append(("unknown URL returns 404 page", s == 404 and b"<title>" in body))
for legacy, target in (("wifi.html", b"homewifi.html"),):
    s, body, _ = get(legacy)
    extra.append((f"legacy {legacy} -> {target.decode()}", s == 200 and target in body))
s, body, _ = get("_tools/build.py")
extra.append(("_tools/ not published", s == 404))
s, body, _ = get("_docs/MAINTENANCE.md")
extra.append(("_docs/ not published", s == 404))
for name, ok in extra:
    print(f"  {'OK  ' if ok else 'FAIL'} {name}")
ok = not bad and all(x for _, x in extra)
print("RESULT:", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
