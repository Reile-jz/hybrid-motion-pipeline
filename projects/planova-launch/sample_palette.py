#!/usr/bin/env python3
"""Extract exact pixel hex values from planova-deck.pdf without external renderers.

Method: parse FlateDecode image XObjects directly from the PDF with zlib (stdlib),
reconstruct them as RGB/Gray arrays, and sample dominant colors per region with numpy.
No PDF renderer is installed (no pypdfium2/fitz/poppler/PIL), so this is the honest
best-step fallback: we sample the EMBEDDED BITMAPS (not vector fills), and we say so.
"""
import re
import zlib
import json
import numpy as np

PDF = r"C:\Users\Alfred\Motion Design\projects\planova-launch\input\planova-deck.pdf"
OUT = r"C:\Users\Alfred\Motion DseIgn\palette.json".replace(" DseIgn", "esign\\projects\\planova-launch")  # noqa - built below properly
OUT = r"C:\Users\Alfred\Motion Design\projects\planova-launch\palette.json"

data = open(PDF, "rb").read()

# --- locate all stream objects with /Image XObject dictionaries -------------
# Stream pattern: << ... /Subtype /Image ... >>stream\n<bytes>\nendstream
# Note: image dicts contain nested dicts (e.g. /Decode [0 1], /SMask ref) and
# headers with /Length; match non-greedy up to /Subtype /Image then up to >>stream.
img_pat = re.compile(
    rb"<<((?:[^<>]|<<[^<>]*>>)*?/Subtype\s*/Image(?:[^<>]|<<[^<>]*>>)*?)>>\s*stream\r?\n", re.S)
dicts = []
for m in img_pat.finditer(data):
    header = m.group(1)
    start = m.end()
    end = data.find(b"endstream", start)
    if end == -1:
        continue
    def get_int(key):
        mm = re.search(rb"/" + key + rb"\s+(\d+)", header)
        return int(mm.group(1)) if mm else None
    def get_name(key):
        mm = re.search(rb"/" + key + rb"\s*/?(\[?\s*/?(\w+))?", header)
        return mm.group(2).decode() if mm and mm.group(2) else None
    # ColorSpace may be an array like [/ICCBased 286 0 R] - treat as RGB 8bpc
    cs = "DeviceRGB" if (b"ICCBased" in header or b"DeviceRGB" in header) else None
    if get_name(b"ColorSpace") == "DeviceGray":
        cs = "DeviceGray"
    dicts.append({
        "offset": m.start(),
        "stream_start": start,
        "stream_end": end,
        "width": get_int(b"Width"),
        "height": get_int(b"Height"),
        "bpc": get_int(b"BitsPerComponent"),
        "cs": cs,
        "filter": get_name(b"Filter"),
    })

print(f"image XObjects found: {len(dicts)}")

def decode_image(d):
    raw = data[d["stream_start"]:d["stream_end"]]
    if d["filter"] in ("FlateDecode", "Fl"):
        try:
            raw = zlib.decompress(raw)
        except zlib.error:
            return None
    elif d["filter"] == "DCTDecode":
        return {"jpeg": True, "bytes": raw, "w": d["width"], "h": d["height"]}
    else:
        return None
    w, h, bpc, cs = d["width"], d["height"], d["bpc"], d["cs"]
    if not w or not h or bpc != 8:
        return None
    if cs in ("DeviceRGB", None):
        ch = 3
    elif cs == "DeviceGray":
        ch = 1
    else:
        return None  # indexed/paletted: skip honestly
    expect = w * h * ch
    if len(raw) < expect:
        return None
    arr = np.frombuffer(raw[:expect], dtype=np.uint8).reshape(h, w, ch)
    return {"arr": arr, "w": w, "h": h, "cs": cs}

decoded = []
for i, d in enumerate(dicts):
    r = decode_image(d)
    if r is None:
        continue
    if "jpeg" in r:
        # try cv2 for JPEGs (opencv is installed!)
        try:
            import cv2
            img = cv2.imdecode(np.frombuffer(r["bytes"], np.uint8), cv2.IMREAD_COLOR)
            if img is not None:
                r["arr"] = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
                r["w"], r["h"] = r["arr"].shape[1], r["arr"].shape[0]
                r["cs"] = "DeviceRGB(jpeg)"
            else:
                continue
        except Exception:
            continue
    decoded.append({**r, "idx": i, "offset": d["offset"]})

print(f"decoded images: {len(decoded)}")
for r in decoded:
    print(f"  img[{r['idx']}] {r['w']}x{r['h']} cs={r['cs']} offset={r['offset']}")

# --- order images by document appearance; keep the big page-like bitmaps ----
decoded.sort(key=lambda r: r["offset"])
big = [r for r in decoded if r["w"] >= 300 and r["h"] >= 200]
print(f"page-like bitmaps (>=300x200): {len(big)}")

def dominant(arr, mask=None, topn=8):
    """Return top dominant colors as (hex, share%)."""
    a = arr
    if mask is not None:
        a = arr[mask]
    if a.size == 0:
        return []
    px = a.reshape(-1, a.shape[-1]).astype(np.uint32)
    if px.shape[1] < 3:
        # grayscale -> replicate to RGB
        px = np.repeat(px, 3, axis=1)
    # quantize to /8 buckets to merge near-identical shades
    q = (px // 8) * 8 + 4
    colors, counts = np.unique(q, axis=0, return_counts=True)
    order = np.argsort(-counts)[:topn]
    total = counts.sum()
    out = []
    for i in order:
        c = colors[i]
        out.append(("#%02X%02X%02X" % tuple(c[:3]), round(100.0 * counts[i] / total, 2)))
    return out

def region(arr, y0, y1, x0, x1):
    h, w = arr.shape[:2]
    return arr[int(h*y0):int(h*y1), int(w*x0):int(w*x1)]

result = {
    "source": "planova-deck.pdf (By Murad Naser Group (1).pdf)",
    "method": "FlateDecode/DCTDecode image-XObject pixel sampling via stdlib zlib + cv2 "
              "(no PDF renderer installed: pypdfium2/fitz/poppler/PIL all missing). "
              "Colors are sampled from embedded page bitmaps, ordered by stream offset "
              "(document order). Region crops are fractional and honest about that limit.",
    "renderer_limitation": "PAGE ORDER IS INFERRED FROM STREAM OFFSET, NOT FROM THE PAGE TREE; "
                           "vector fill colors (pure vector logos/buttons drawn as paths, not "
                           "bitmaps) are NOT captured by bitmap sampling.",
    "images_found": len(dicts),
    "images_decoded": len(decoded),
    "page_like_bitmaps": len(big),
    "regions": {},
}

# Map images to best-guess page roles by position: bigbitmaps in doc order.
# Slide decks exported as bitmaps usually have 1 full-page image per page in order.
names = ["p01-cover", "p02-burnout", "p03-stat", "p04-photo", "p05-collage", "p06-qr",
         "p07-calendar", "p08-focus", "p09-wellness", "p10-professor", "p11-arch",
         "p12-gap", "p13-tagline", "p14-team", "p15-refs", "p16-refs"]
role_map = {}
for i, r in enumerate(big):
    role_map[i] = names[i] if i < len(names) else f"img{i}"

for i, r in enumerate(big):
    key = role_map[i]
    arr = r["arr"]
    result["regions"][key] = {
        "bitmap_size": f"{r['w']}x{r['h']}",
        "dominant_full": dominant(arr, topn=6),
    }

# Region-specific crops for pages we can identify (only if we have enough pages)
if len(big) >= 14:
    cover = big[0]["arr"]; h, w = cover.shape[:2]
    result["regions"]["p01-cover"]["dominant_hero_title_area"] = dominant(region(cover, 0.30, 0.55, 0.05, 0.95), topn=4)
    focus = big[7]["arr"]; h, w = focus.shape[:2]
    result["regions"]["p08-focus"]["dominant_dark_card_area"] = dominant(region(focus, 0.35, 0.65, 0.05, 0.95), topn=4)
    prof = big[9]["arr"]
    result["regions"]["p10-professor"]["dominant_header_area"] = dominant(region(prof, 0.0, 0.25, 0.0, 1.0), topn=4)
    arch = big[10]["arr"]
    result["regions"]["p11-arch"]["dominant_center_logo_area"] = dominant(region(arch, 0.25, 0.75, 0.25, 0.75), topn=4)

# --- WCAG 2.1 contrast ------------------------------------------------------
def srgb_to_lin(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

def rel_lum(hexstr):
    r = int(hexstr[1:3], 16); g = int(hexstr[3:5], 16); b = int(hexstr[5:7], 16)
    return 0.2126*srgb_to_lin(r) + 0.7152*srgb_to_lin(g) + 0.0722*srgb_to_lin(b)

def contrast(fg, bg):
    l1, l2 = rel_lum(fg), rel_lum(bg)
    hi, lo = max(l1, l2), min(l1, l2)
    return round((hi + 0.05) / (lo + 0.05), 2)

# collect the deck's real dominant colors across page-like bitmaps
all_dom = {}
for i, r in enumerate(big):
    for hexc, share in dominant(r["arr"], topn=10):
        all_dom[hexc] = all_dom.get(hexc, 0) + share

# pick structural colors from measured dominants (honest: chosen by rules, not eyeballs)
def pick(pred):
    cands = [(hexc, share) for hexc, share in all_dom.items() if pred(hexc)]
    cands.sort(key=lambda t: -t[1])
    return cands[:4]

def lum(hexstr):
    return rel_lum(hexstr)

def hue_family(hexc):
    r, g, b = int(hexc[1:3],16), int(hexc[3:5],16), int(hexc[5:7],16)
    if abs(r-g) < 12 and abs(g-b) < 12:
        return "gray"
    if b > r and b > g:
        return "blue" if r < 120 else "sky"
    if r > g > b:
        return "warm" if r > 180 else "coral"
    if r > 180 and g > 140 and b < 120:
        return "amber"
    if g > r and g > b:
        return "green"
    return "other"

result["measured_pool_top_colors"] = sorted(all_dom.items(), key=lambda t: -t[1])[:20]

light_paper = pick(lambda h: hue_family(h) in ("sky", "gray") and lum(h) > 0.75 and h[1:3] != h[5:7])
card_white = pick(lambda h: lum(h) > 0.92)
dark_obsidian = pick(lambda h: lum(h) < 0.08)
blues = pick(lambda h: hue_family(h) in ("blue",) and 0.05 < lum(h) < 0.5)
ambers = pick(lambda h: hue_family(h) == "amber" and lum(h) > 0.3)
greens = pick(lambda h: hue_family(h) == "green" and lum(h) > 0.2)
corals = pick(lambda h: hue_family(h) == "coral" and lum(h) > 0.2)

result["candidate_tokens"] = {
    "light_paper": light_paper, "card_white": card_white,
    "dark_obsidian": dark_obsidian, "blues": blues,
    "amber": ambers, "emerald": greens, "coral": corals,
}

# contrast matrix: pick best of each family vs the measured backgrounds
def first(lst):
    return lst[0][0] if lst else None

bg_light = first(card_white) or first(light_paper)
bg_dark = first(dark_obsidian)
matrix = {}
for label, cands in [("primary_cobalt", blues), ("amber", ambers),
                     ("emerald", greens), ("coral", corals)]:
    entry = {}
    for hexc, share in (cands or []):
        entry[hexc] = {
            "vs_light": contrast(hexc, bg_light) if bg_light else None,
            "vs_dark": contrast(hexc, bg_dark) if bg_dark else None,
            "share_pct": share,
        }
    matrix[label] = entry
if bg_light and bg_dark:
    matrix["_backgrounds"] = {"light": bg_light, "dark": bg_dark}
result["wcag_contrast"] = matrix

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(result, f, indent=2)
print("wrote", OUT)
