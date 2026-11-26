#!/usr/bin/env python3
"""Optimise site images in place (run from the repo root):  python3 _tools/images.py

For every JPEG/PNG in images/ (not already processed, see _tools/images-manifest.json):
  * applies EXIF orientation, then STRIPS ALL METADATA (GPS location, camera, dates).
    The ICC colour profile is kept so iPhone (Display P3) photos keep their colours.
  * resizes to a sensible maximum (photos 1600px long edge, logos smaller) and
    re-saves under the SAME filename (old URLs keep working; fallback for old browsers)
  * writes WebP versions: <stem>.webp (same size) plus <stem>-960.webp / <stem>-480.webp
New images: drop the original into images/ and re-run. Originals stay in git history / backups.
Requires Pillow (pip install pillow).
"""
import hashlib, json, os, sys
from PIL import Image, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(ROOT, "images")
MANIFEST = os.path.join(ROOT, "_tools", "images-manifest.json")
PHOTO_MAX, VARIANTS = 1600, (960, 480)
# Per-file caps (longest edge, px) for logos/graphics displayed small.
CAPS = {"future-proof-logo.png": 525, "ubiquiti-logo.jpg": 800, "ubiquiti_logo_png_(1).png": 800,
        "Asus logo.jpg": 600, "Ruijie logo.png": 600, "fop_made_in_australia_2.1_blank 4.png": 400,
        "reyee.png": 361, "unnamed.png": 512}
NO_VARIANTS = set(CAPS)  # small graphics: a single WebP is enough

def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()

def is_source(name):
    stem, ext = os.path.splitext(name)
    return ext.lower() in (".jpg", ".jpeg", ".png") and not stem.endswith(("-960", "-480"))

def main():
    man = json.load(open(MANIFEST)) if os.path.exists(MANIFEST) else {}
    stems = {}
    for name in sorted(os.listdir(IMG)):
        if is_source(name):
            stem = os.path.splitext(name)[0]
            if stem in stems: sys.exit(f"stem clash: {name} vs {stems[stem]}")
            stems[stem] = name
    total_before = total_after = 0
    for name in sorted(stems.values()):
        path = os.path.join(IMG, name)
        if man.get(name, {}).get("out_sha") == sha(path):
            continue  # already optimised
        before = os.path.getsize(path)
        im = Image.open(path)
        icc = im.info.get("icc_profile")
        im = ImageOps.exif_transpose(im)          # bake rotation in before stripping EXIF
        if getattr(im, "n_frames", 1) > 1: im.seek(0)  # MPO (iPhone depth data) -> first frame
        is_png = name.lower().endswith(".png")
        im = im.convert("RGBA" if is_png and im.mode in ("RGBA", "LA", "P") else "RGB")
        cap = CAPS.get(name, PHOTO_MAX)
        if max(im.size) > cap:
            im.thumbnail((cap, cap), Image.LANCZOS)
        extra = {"icc_profile": icc} if icc else {}
        # Re-save under the same name WITHOUT exif= -> no metadata is written.
        if is_png:
            im.save(path, "PNG", optimize=True, **extra)
        else:
            im.save(path, "JPEG", quality=82, optimize=True, progressive=True, subsampling="4:2:0", **extra)
        stem = os.path.splitext(name)[0]
        outs = {}
        def webp(img, dst):
            img.save(dst, "WEBP", quality=78 if not is_png else 85, method=6, **extra)
            outs[os.path.basename(dst)] = os.path.getsize(dst)
        webp(im, os.path.join(IMG, stem + ".webp"))
        if name not in NO_VARIANTS:
            for w in VARIANTS:
                if max(im.size) > w * 1.15:
                    v = im.copy(); v.thumbnail((w, w), Image.LANCZOS)
                    webp(v, os.path.join(IMG, f"{stem}-{w}.webp"))
        after = os.path.getsize(path)
        total_before += before; total_after += after
        man[name] = {"src_sha_before": man.get(name, {}).get("src_sha_before") or None,
                     "size": list(im.size), "out_sha": sha(path), "bytes_before": before,
                     "bytes_after": after, "webp": outs}
        print(f"{name:45s} {before//1024:6d} KB -> {after//1024:5d} KB  {im.size}  webp:{sum(outs.values())//1024} KB total")
    json.dump(man, open(MANIFEST, "w"), indent=1, sort_keys=True)
    if total_before:
        print(f"TOTAL originals {total_before/1048576:.1f} MB -> {total_after/1048576:.1f} MB")

if __name__ == "__main__":
    main()
