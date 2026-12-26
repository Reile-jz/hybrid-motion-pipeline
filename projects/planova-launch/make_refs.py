#!/usr/bin/env python3
"""Save reference PNGs as DIRECT crops of the embedded page bitmaps (dashboard/UI
screenshots in the deck are embedded as full-bleed images; we export the largest ones).

Honest method note: no PDF renderer exists in this venv (pypdfium2/fitz/poppler/PIL all
missing, zero installs allowed), so refs are the embedded bitmaps themselves - NOT full-page
renders. Vector text/logos drawn as PDF paths are not in these files. Each output is named
by its source image object; page-role mapping is inferred from text extraction
(text-pages.json) + image order and must be confirmed by the Human Eye.
"""
import re
import zlib
import json
import numpy as np
import cv2

PDF = r"C:\Users\Alfred\Motion Design\projects\planova-launch\input\planova-deck.pdf"
OUTDIR = r"C:\Users\Alfred\Motion Design\projects\planova-launch\refs"

data = open(PDF, "rb").read()

img_pat = re.compile(
    rb"<<((?:[^<>]|<<[^<>]*>>)*?/Subtype\s*/Image(?:[^<>]|<<[^<>]*>>)*?)>>\s*stream\r?\n", re.S)

made = []
for i, m in enumerate(img_pat.finditer(data)):
    hdr = m.group(1)
    w = int(re.search(rb"/Width\s+(\d+)", hdr).group(1))
    h = int(re.search(rb"/Height\s+(\d+)", hdr).group(1))
    gray = b"DeviceGray" in hdr
    ch = 1 if gray else 3
    raw = zlib.decompress(data[m.end():data.find(b"endstream", m.end())])
    expect = w * h * ch
    if len(raw) < expect:
        continue
    arr = np.frombuffer(raw[:expect], dtype=np.uint8).reshape(h, w, ch)
    if ch == 1:
        arr = cv2.cvtColor(arr, cv2.COLOR_GRAY2BGR)
    else:
        arr = cv2.cvtColor(arr, cv2.COLOR_RGB2BGR)
    out = rf"{OUTDIR}\img-{i:02d}-{w}x{h}.png"
    cv2.imwrite(out, arr)
    made.append({"file": f"img-{i:02d}-{w}x{h}.png", "w": w, "h": h, "gray": gray})
    print(f"img-{i:02d}: {w}x{h} {'gray' if gray else 'rgb'}")

json.dump(made, open(rf"{OUTDIR}\_made.json", "w"), indent=1)
print(f"saved {len(made)} bitmaps")
