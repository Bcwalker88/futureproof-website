"""DRY-RUN history remediation (run inside a THROWAWAY mirror clone; never push from here without approval).
Losslessly removes EXIF/XMP/MPF segments (incl. GPS) from the image blobs listed in /tmp/gps_blobs.json,
rewriting history with git-filter-repo. Image pixels are untouched (no re-encode)."""
import json, struct, sys
import git_filter_repo as fr

IDS = set(json.load(open("/tmp/gps_blobs.json")))

def strip_jpeg(d: bytes) -> bytes:
    if d[:2] != b"\xff\xd8":
        return d
    out, i = bytearray(b"\xff\xd8"), 2
    while i < len(d):
        if d[i] != 0xFF:
            raise ValueError("bad marker")
        m = d[i + 1]
        if m == 0xDA:                                   # start of scan: copy rest up to first EOI
            eoi = d.find(b"\xff\xd9", i)
            out += d[i:eoi + 2] if eoi != -1 else d[i:]
            return bytes(out)                           # drops MPO secondary frames (depth/HDR maps + their EXIF)
        ln = struct.unpack(">H", d[i + 2:i + 4])[0]
        seg = d[i:i + 2 + ln]
        drop = (m == 0xE1) or (m == 0xE2 and seg[4:8] == b"MPF\x00")   # APP1 = Exif/XMP, APP2 MPF
        if not drop:
            out += seg
        i += 2 + ln
    return bytes(out)

changed = []
def blob_cb(blob, _meta):
    if blob.original_id and blob.original_id.decode() in IDS:
        new = strip_jpeg(blob.data)
        if new != blob.data:
            blob.data = new
            changed.append(blob.original_id.decode()[:10])

args = fr.FilteringOptions.parse_args(["--force", "--quiet"])
fr.RepoFilter(args, blob_callback=blob_cb).run()
print("blobs rewritten:", len(changed))
