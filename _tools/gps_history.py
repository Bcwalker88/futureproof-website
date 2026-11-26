"""Scan every image blob in a git repository's full history for GPS EXIF. Usage: gps_history.py <repo.git>"""
import io, subprocess, sys, collections, json
from PIL import Image
repo = sys.argv[1]
def git(*a, inp=None):
    return subprocess.run(["git", "-C", repo, *a], capture_output=True, input=inp, check=True).stdout
objs = git("rev-list", "--objects", "--all").decode("utf-8", "replace").splitlines()
paths = collections.defaultdict(set)
for line in objs:
    sha, _, path = line.partition(" ")
    if path.lower().endswith((".jpg", ".jpeg", ".png", ".webp", ".heic")):
        paths[sha].add(path)
gps_blobs = {}
for sha, ps in paths.items():
    data = git("cat-file", "blob", sha)
    try:
        im = Image.open(io.BytesIO(data)); ex = im.getexif(); g = ex.get_ifd(34853) if ex else {}
    except Exception:
        continue
    if g and 2 in g and 4 in g:
        lat = g[2]; lon = g[4]
        to_deg = lambda v: float(v[0]) + float(v[1]) / 60 + float(v[2]) / 3600
        gps_blobs[sha] = {"paths": sorted(ps), "lat": round(-to_deg(lat) if g.get(1) == "S" else to_deg(lat), 3),
                          "lon": round(to_deg(lon), 3), "bytes": len(data), "camera": ex.get(272)}
# which commits introduced them
first = {}
for sha in gps_blobs:
    for p in gps_blobs[sha]["paths"]:
        log = git("log", "--all", "--format=%h %ad", "--date=short", "--diff-filter=A", "--", p).decode().split("\n")
        first.setdefault(sha, set()).update(x for x in log if x)
refs = git("for-each-ref", "--format=%(refname)").decode().split()
print(f"image blobs in history: {len(paths)}; with GPS coordinates: {len(gps_blobs)}")
print(f"refs scanned ({len(refs)}): {', '.join(refs)[:400]}")
locs = collections.Counter((v["lat"], v["lon"]) for v in gps_blobs.values())
print(f"distinct locations (rounded ~100 m): {len(locs)}")
for sha, v in sorted(gps_blobs.items(), key=lambda kv: kv[1]["paths"]):
    print(f"  {sha[:10]} {v['camera'] or '':18s} ~({v['lat']}, {v['lon']})  {', '.join(v['paths'])[:90]}")
json.dump({k: {**v, "paths": v["paths"]} for k, v in gps_blobs.items()}, open("/tmp/gps_blobs.json", "w"), indent=1)
