#!/usr/bin/env python3
"""Phase 1.5 Step 2: targeted palette re-sampling with semantic accents + full WCAG.

Sources: embedded deck bitmaps in refs\\ (img-NN). Modes computed on hue-filtered
masks (QR-black 0-10 and pure margins excluded). Writes palette.json (v2).
"""
import json
import numpy as np
import cv2

R = r"C:\Users\Alfred\Motion Design\projects\planova-launch\refs"
OUT = r"C:\Users\Alfred\Motion Design\projects\planova-launch\palette.json"


def load(n):
    img = cv2.imread(rf"{R}\img-{n}.png")
    return cv2.cvtColor(img, cv2.COLOR_BGR2RGB)


def mode_of(rgb, mask, q=4):
    px = rgb[mask].astype(np.uint32)
    if len(px) < 50:
        return None, 0.0
    qq = (px // q) * q + q // 2
    colors, counts = np.unique(qq, axis=0, return_counts=True)
    i = np.argmax(counts)
    return "#%02X%02X%02X" % tuple(colors[i][:3]), round(100.0 * counts[i] / len(px), 2)


def median_of(rgb, mask):
    px = rgb[mask]
    if len(px) < 50:
        return None
    return "#%02X%02X%02X" % tuple(np.median(px, axis=0).astype(int)[:3])


def srgb_lin(c):
    c = np.asarray(c, float) / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def lum(hexs):
    return float(0.2126 * srgb_lin(int(hexs[1:3], 16)) + 0.7152 * srgb_lin(int(hexs[3:5], 16)) + 0.0722 * srgb_lin(int(hexs[5:7], 16)))


def ratio(fg, bg):
    l1, l2 = lum(fg), lum(bg)
    hi, lo = max(l1, l2), min(l1, l2)
    return round((hi + 0.05) / (lo + 0.05), 2)


def shift_to_aa(hexs, bg, target=4.5):
    """Minimal luminance shift keeping hue; direction auto-picked vs bg luminance."""
    r, g, b = int(hexs[1:3], 16), int(hexs[3:5], 16), int(hexs[5:7], 16)
    base = np.array([r, g, b], float)
    toward = "dark" if lum(bg) > lum(hexs) else "light"
    for k in np.arange(1.0, 3.0, 0.02):
        v = base * (k if toward == "light" else 1.0 / k)
        v = np.clip(v, 0, 255)
        h = "#%02X%02X%02X" % tuple(int(round(x)) for x in v)
        if ratio(h, bg) >= target:
            return h, round(ratio(h, bg), 2)
    return None, None


cal = load("06-705x435")    # calendar dashboard: coral Today/Overload + amber ring
prof = load("16-1200x828")  # professor side: purple BSCS 2B header + blue buttons
focus = load("03-429x520")  # focus studio: slate camera card
cover = load("19-1522x824") # cover/dashboard teaser: emerald + card surface
well = load("20-1332x721")  # wellness: emerald Private by default

r, g, b = cal[:, :, 0].astype(int), cal[:, :, 1].astype(int), cal[:, :, 2].astype(int)
rp, gp, bp = prof[:, :, 0].astype(int), prof[:, :, 1].astype(int), prof[:, :, 2].astype(int)
rf, gf, bf = focus[:, :, 0].astype(int), focus[:, :, 1].astype(int), focus[:, :, 2].astype(int)
rc, gc, bc = cover[:, :, 0].astype(int), cover[:, :, 1].astype(int), cover[:, :, 2].astype(int)
rw, gw, bw = well[:, :, 0].astype(int), well[:, :, 1].astype(int), well[:, :, 2].astype(int)

tokens = {}
tokens["outer_drafting_bg"] = median_of(cover, (rc > 235) & (gc > 235) & (bc > 240) & ~((rc > 250) & (gc > 250) & (bc > 250)))
tokens["card_surface"] = median_of(cover, (rc > 250) & (gc > 250) & (bc > 250))
slate_mask = (rf > 25) & (rf < 75) & (gf > 35) & (gf < 90) & (bf > 55) & (bf < 120) & (bf > rf)
tokens["dark_slate_bg"] = median_of(focus, slate_mask)
head_mask = (rc < 60) & (gc < 70) & (bc < 100) & (bc > rc)
tokens["headline_navy"] = median_of(cover, head_mask)

logo = load("00-410x410")
rl, gl, bl = logo[:, :, 0].astype(int), logo[:, :, 1].astype(int), logo[:, :, 2].astype(int)
h_, w_ = logo.shape[:2]
yy, xx = np.mgrid[0:h_, 0:w_]
circ = (xx - 203) ** 2 + (yy - 203) ** 2 < 130 ** 2
bluec = circ & (bl > rl + 20) & (bl > gl + 20)
tokens["blue_grad_top"] = mode_of(logo, bluec & (yy < 160))[0]
tokens["blue_grad_bottom"] = mode_of(logo, bluec & (yy > 250))[0]
btn_mask = (rp > 40) & (rp < 110) & (gp > 90) & (gp < 160) & (bp > 180) & (bp > rp + 80)
tokens["btn_primary"] = mode_of(prof, btn_mask)[0]
pur_mask = (rp > 90) & (rp < 200) & (bp > 140) & (bp > gp + 30) & (rp > gp + 20)
tokens["purple_bscs2b"] = mode_of(prof, pur_mask)[0]
am_mask = (r > 170) & (g > 120) & (b < 130) & (g > (r * 0.62)) & (g < (r * 0.95))
tokens["amber_focus"] = mode_of(cal, am_mask)[0]
em_well = (gw > 110) & (gw > rw + 25) & (gw > bw + 15)
em_cov = (gc > 110) & (gc > rc + 25) & (gc > bc + 15)
tokens["emerald_safe"] = mode_of(well, em_well)[0] or mode_of(cover, em_cov)[0]
co_mask = (r > 170) & (r > b + 70) & (g < (r * 0.62)) & (r > g + 80)
tokens["coral_alert"] = mode_of(cal, co_mask)[0]
gray_mask = (rc > 120) & (rc < 210) & (abs(rc - gc) < 12) & (abs(gc - bc) < 14)
tokens["muted_border"] = median_of(cover, (rc > 180) & (rc < 225) & (abs(rc - gc) < 8) & (abs(gc - bc) < 10))
tokens["muted_caption"] = median_of(cover, (rc > 90) & (rc < 170) & (abs(rc - gc) < 10) & (abs(gc - bc) < 12))

light_bg = tokens["outer_drafting_bg"]
card_bg = tokens["card_surface"]
dark_bg = tokens["dark_slate_bg"]

accents = ["purple_bscs2b", "amber_focus", "emerald_safe", "coral_alert",
           "btn_primary", "blue_grad_top", "blue_grad_bottom", "headline_navy"]
wcag = {}
for name in accents:
    hx = tokens[name]
    if not hx:
        continue
    e = {"vs_outer": ratio(hx, light_bg), "vs_card": ratio(hx, card_bg), "vs_slate": ratio(hx, dark_bg)}
    if e["vs_outer"] < 4.5:
        cand, r1 = shift_to_aa(hx, light_bg)
        e["aa_on_outer"] = cand
    if e["vs_slate"] < 4.5:
        cand, r2 = shift_to_aa(hx, dark_bg)
        e["aa_on_slate"] = cand
    wcag[name] = e

white_on = {}
for name in ["btn_primary", "blue_grad_bottom", "purple_bscs2b", "coral_alert", "blue_grad_top"]:
    hx = tokens[name]
    if not hx:
        continue
    rr = ratio("#FFFFFF", hx)
    e = {"white_text": rr, "verdict": "PASS_AA" if rr >= 4.5 else ("PASS_LARGE_UI" if rr >= 3.0 else "FAIL")}
    if rr < 4.5:
        dark = "#%02X%02X%02X" % tuple(max(0, int(hx[i:i + 2], 16) - 40) for i in (1, 3, 5))
        e["darkened_for_aa"] = dark
        e["darkened_ratio"] = ratio("#FFFFFF", dark)
    white_on[name] = e

ink = {}
for ink_name, hx in [("primary_ink", "#0E1A2B"), ("secondary_ink", tokens["muted_caption"] or "#555F6B")]:
    ink[ink_name] = {"vs_outer": ratio(hx, light_bg), "vs_card": ratio(hx, card_bg),
                     "vs_slate": ratio(hx, dark_bg),
                     "on_slate_candidate": "#F2F7FC" if ratio(hx, dark_bg) < 4.5 else None}

out = {
    "source": "embedded deck bitmaps (refs/img-NN.png), hue-filtered mode/median sampling",
    "excluded": "QR black (#000000-#0A0A0A) and pure page margins excluded from masks",
    "version": "v2 - Phase 1.5 semantic accents + white-on-button WCAG",
    "tokens": tokens,
    "wcag_accents": wcag,
    "wcag_white_on_button": white_on,
    "wcag_ink": ink,
    "backgrounds": {"outer_drafting_bg": light_bg, "card_surface": card_bg, "dark_slate_bg": dark_bg},
    "limitation": "bitmap sampling of embedded screenshots; vector-only fills (logo path strokes) approximated by bitmap modes",
}
json.dump(out, open(OUT, "w"), indent=2)
print("tokens:")
for k, v in tokens.items():
    print("  %-18s %s" % (k, v))
print("white-on-button:")
for k, v in white_on.items():
    print("  %-18s %s" % (k, v))
