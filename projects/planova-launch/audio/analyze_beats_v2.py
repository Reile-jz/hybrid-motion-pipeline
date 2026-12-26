#!/usr/bin/env python3
"""Phase 1.5 Step 1: beats v2 - riff-locked anchors (MEASURED) + eighth-grid triplets.

Anchors are measured strong low-mid slams. Triad sub-hits are compressed-masked in
the low band, so visual triplets are snapped to the measured eighth grid
(quarter/2) anchored on the measured E downbeats, flagged 'snapped_from'.
Overwrites beats.json (v1 backed up as beats-v1.json). Regenerates onset-check.png
with 0-32 s overview + zoomed 0-16 s riff panel.
"""
import wave
import json
import numpy as np
from scipy.signal import stft

WAV = r"C:\Users\Alfred\Motion Design\projects\planova-launch\audio\full-48k.wav"
OUT = r"C:\Users\Alfred\Motion Design\projects\planova-launch\audio\beats.json"
V1 = r"C:\Users\Alfred\Motion Design\projects\planova-launch\audio\beats-v1.json"
FPS = 60
SR = 48000

with wave.open(WAV, "rb") as w:
    n = w.getnframes()
    audio = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768.0
dur = len(audio) / SR

N_FFT, HOP = 2048, 256
f, t, Z = stft(audio, fs=SR, nperseg=N_FFT, noverlap=N_FFT - HOP, padded=False)
S = np.abs(Z)


def band(lo, hi):
    return S[(f >= lo) & (f <= hi), :].sum(axis=0)


def flux(env):
    d = np.diff(env, prepend=env[0])
    d[d < 0] = 0
    return d


def smooth(x, ms):
    k = max(1, int(SR / 1000 * ms / HOP))
    ker = np.hanning(k * 2 + 1)
    ker /= ker.sum()
    return np.convolve(x, ker, mode="same")


def peaks(env_flux, min_gap_ms, sens=1.3, tmax=40.0):
    thr = smooth(env_flux, 300) * sens + env_flux.std() * 0.3
    gap = int(min_gap_ms / 1000 * SR / HOP)
    out, last = [], -gap
    for i in range(1, len(env_flux) - 1):
        if t[i] > tmax:
            break
        if env_flux[i] > env_flux[i - 1] and env_flux[i] >= env_flux[i + 1] and env_flux[i] > thr[i]:
            if i - last >= gap:
                out.append(i)
                last = i
            elif env_flux[i] > env_flux[out[-1]]:
                out[-1] = i
                last = i
    return out


high = flux(band(2000, 8000))
lowmid = flux(band(80, 450))
vocal = flux(band(500, 3500))
high_peaks = peaks(high, 100)
low_peaks = peaks(lowmid, 140)
voc_peaks = peaks(vocal, 120, sens=1.2)

QUARTER = 0.6645   # measured grid (90.3 BPM mode; hats 0.512->3.856 = 5*0.6688)
EIGHTH = QUARTER / 2.0

# ---- measured anchors (from dump_transient_v2.py output) --------------------
MEASURED_TICKS = [0.512, 1.179, 1.861, 2.517, 3.195, 3.856]
PREROLL_WEAK = [4.501, 5.157]
RIFF1_E = 5.792          # alt measured: 6.459 (Human Ear to pick)
RIFF1_QUARTERS = [6.459, 7.115, 7.749, 8.421, 9.067, 9.728, 10.384, 11.040]
RIFF1_SUB_WEAK = [5.973, 6.811, 6.976, 7.349, 8.123, 8.667, 9.243, 10.064, 10.715, 11.259]
RIFF2_E = 11.685
RIFF2_QUARTERS = [12.357, 13.003, 13.664, 14.315]
RIFF2_FILL_EIGHTHS = [14.485, 14.795, 14.971, 15.280, 15.472]
VOCAL_DROP = 18.176
RUNNERUPS = [15.920, 16.880]
CUT = 31.931


def nearest(i_list, t0, tol=0.05):
    return next((i for i in i_list if abs(t[i] - t0) < tol), None)


events = []


def add(id_, tt, band_name, conf, notes, snapped_from=None, strength=None):
    e = {
        "id": id_,
        "t_sec": round(float(tt), 3),
        "frame_60fps": int(round(tt * FPS)),
        "delta_ms_prev": None,
        "band": band_name,
        "confidence": conf,
        "notes": notes,
    }
    if snapped_from:
        e["snapped_from"] = snapped_from
    if strength is not None:
        e["peak_norm"] = strength
    events.append(e)


for k, tt in enumerate(MEASURED_TICKS, 1):
    add(f"tick_{k}", tt, "high", "high",
        f"muted stick/hi-hat #{k} of 6 measured (not 4 - extra hats get micro-ticks)")
for k, tt in enumerate(PREROLL_WEAK, 1):
    add(f"preroll_pick_{k}", tt, "high", "low", "weak pre-riff pick/guitar slide")

add("riff1_E", RIFF1_E, "lowmid", "high",
    "first full-band slam (norm 0.925). ALT MEASURED ANCHOR: 6.459 (norm 0.867) - "
    "Human Ear picks true E; grid fits both (adjacent quarters)")

# snapped D-D-D / A-A-A triplets on the measured eighth grid, anchored to E
d_start = RIFF1_E + 2 * QUARTER  # 7.121 - matches measured 7.115 slam
for k in range(3):
    tt = d_start + k * EIGHTH
    m = nearest(low_peaks, tt)
    measured = m is not None
    add(f"riff1_D{k+1}", tt if not measured else t[m], "lowmid",
        "high" if measured else "medium",
        ("measured onset within 50 ms of snapped eighth" if measured
         else "snapped: masked in low band (weak sub-peak nearby)"),
        snapped_from=f"riff1_E@{RIFF1_E} + eighth grid {EIGHTH:.4f}s" if not measured else None)
a_start = d_start + 3 * QUARTER  # 9.114 - matches measured 9.067
for k in range(3):
    tt = a_start + k * EIGHTH
    m = nearest(low_peaks, tt)
    measured = m is not None
    add(f"riff1_A{k+1}", tt if not measured else t[m], "lowmid",
        "high" if measured else "medium",
        ("measured onset within 50 ms of snapped eighth" if measured
         else "snapped: masked in low band"),
        snapped_from=f"riff1_E@{RIFF1_E} + eighth grid" if not measured else None)
add("riff1_lick_zone", 10.384, "high", "ambiguous",
    "lick/fill boundary ambiguous (measured high-band bursts 10.384-11.029)")

add("riff2_E", RIFF2_E, "lowmid", "high",
    "second slam cluster start (norm 0.914). riff2_E - riff1_E = 5.893 s "
    "(8.86 quarters) vs CD-predicted 5.226 s from 6.459 anchor - Human Ear to confirm")
for k, tt in enumerate(RIFF2_QUARTERS, 1):
    conf = "medium" if tt == 12.357 else "high"
    add(f"riff2_D{k}", tt, "lowmid", conf,
        "measured chord slam" + (" (weak - ride/lick masking)" if conf == "medium" else ""))
for k, tt in enumerate(RIFF2_FILL_EIGHTHS, 1):
    add(f"riff2_fill_e{k}", tt, "lowmid", "medium",
        "measured eighth-note fill onset (0.15-0.31 s spacings)")
add("fill_start", 15.285, "high", "ambiguous",
    "drum-fill build into vocal (bounds ambiguous 15.285-16.880)")
add("vocal_drop", VOCAL_DROP, "vocal", "high",
    "strongest vocal-band jump 15-20 s (norm 0.936). Runner-ups measured: "
    + ", ".join(f"{x}s" for x in RUNNERUPS) + " - Human Ear confirms entry")

# chorus bar downbeats 18-32 s (measured strong lowmid slams)
chorus = [18.176, 18.848, 19.504, 20.160, 20.821, 21.483]
v1raw = json.load(open(V1))["raw_onsets_first_40s"]
for r in v1raw:
    if 22.0 <= r["t_sec"] <= 32.0 and r["band"] == "lowmid" and r["strength"] >= 0.55:
        chorus.append(r["t_sec"])
chorus = sorted(set(round(x, 3) for x in chorus))
for k, tt in enumerate(chorus, 1):
    add(f"chorus_bar_{k}", tt, "lowmid", "high", "measured chorus bar downbeat")

add("recommended_cut_out", CUT, "lowmid", "high",
    "strongest downbeat in 28-33 s (Option B cut; fade starts ON this hit)")

# deltas
for a, b in zip(events, events[1:]):
    b["delta_ms_prev"] = int(round((b["t_sec"] - a["t_sec"]) * 1000))
    b["delta_frames_prev"] = b["frame_60fps"] - a["frame_60fps"]

# raw sub-beat peaks for CD inspection
raw = [{"t_sec": round(float(t[i]), 3), "frame": int(round(t[i] * FPS)), "band": b,
       "strength": round(float(ef[i] / mx), 3)}
       for b, pk, ef, mx in [("high", high_peaks, high, high.max()),
                             ("lowmid", low_peaks, lowmid, lowmid.max()),
                             ("vocal", voc_peaks, vocal, vocal.max())]
       for i in pk if t[i] < 40.0]
raw.sort(key=lambda r: r["t_sec"])

out = {
    "source_file": "full-48k.wav (AC/DC Back in Black intro - local demo/pitch only; swap instrumental before public)",
    "version": "v2 - Phase 1.5 riff-locked anchors + snapped eighth triplets",
    "sample_rate": SR,
    "slice_duration_s": round(dur, 3),
    "total_frames_60fps": int(round(dur * FPS)),
    "measured_bpm": 90.3,
    "measured_quarter_s": QUARTER,
    "measured_eighth_s": round(EIGHTH, 4),
    "two_bar_period_candidates_s": {"from_5.792": 5.893, "from_6.459": 5.226},
    "analysis_hop_ms": round(1000 * HOP / SR, 2),
    "anchor_conflicts": [
        "riff1_E: 5.792 vs 6.459 (both measured strong slams one quarter apart)",
        "E-to-E: 5.893 s (8.86 q) vs CD-predicted 5.226 s (8.0 q @ 91.9 BPM)",
        "vocal_drop runner-ups 15.920/16.880 vs chosen 18.176",
    ],
    "events": events,
    "raw_onsets_first_40s": raw,
    "method": "STFT n_fft=2048 hop=256; bands high 2-8k / lowmid 80-450 / vocal 0.5-3.5k; "
              "rectified flux, adaptive peaks (140ms refractory). Anchors measured; triad "
              "sub-hits snapped to measured eighth grid anchored on riff1_E, flagged snapped_from.",
}
with open(OUT, "w") as fh:
    json.dump(out, fh, indent=1, default=float)
print("wrote", OUT, "-", len(events), "events")
for e in events:
    sn = " [SNAP]" if e.get("snapped_from") else ""
    print("  %-18s t=%7.3f f=%4d d=%5s %s%s" % (
        e["id"], e["t_sec"], e["frame_60fps"],
        e["delta_ms_prev"] if e["delta_ms_prev"] is not None else "-", e["confidence"], sn))

# ---- diagnostic chart: overview + zoom panel (cv2) --------------------------
import cv2


def draw_panel(W, H, t0, t1, title, mark_events, y0=0):
    img = np.full((H, W, 3), 255, np.uint8)
    seg = audio[int(t0 * SR):int(t1 * SR)]
    step = max(1, len(seg) // W)
    for x in range(W):
        v = seg[min(len(seg) - 1, x * step)]
        y = int(H / 2 - v * H / 2.2) + y0
        img[max(y0, min(H + y0 - 1, y)), x] = (190, 190, 190)

    def draw_band(env, mx, color, y_base, span):
        i0, i1 = np.searchsorted(t, [t0, t1])
        envseg = env[i0:i1]
        step2 = max(1, len(envseg) // W)
        for x in range(W):
            i = min(len(envseg) - 1, x * step2)
            y = int(y_base + y0 - envseg[i] / (mx + 1e-9) * span)
            img[max(y0, min(H + y0 - 1, y)), x] = color
    draw_band(lowmid, lowmid.max(), (0, 0, 220), H - 30, int(H * 0.3))
    draw_band(high, high.max(), (220, 120, 0), H - 30, int(H * 0.3))
    for eid, tt, col, solid in mark_events:
        x = int((tt - t0) / (t1 - t0) * W)
        cv2.line(img, (x, y0), (x, y0 + H - 1), col, 2 if solid else 1)
        cv2.putText(img, eid[:12], (x + 2, y0 + 14), cv2.FONT_HERSHEY_SIMPLEX, 0.35, col, 1)
    cv2.putText(img, title, (8, y0 + H - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1)
    return img


solid = [(e["id"], e["t_sec"], (0, 128, 0), True)
         for e in events if not e["id"].startswith("chorus") and e["confidence"] != "low"]
quart_marks = [(f"q{k+1}", tt, (150, 150, 150), False) for k, tt in enumerate(RIFF1_QUARTERS)]
overview = draw_panel(1800, 420, 0, 32.0, "OVERVIEW 0-32s (green=solid events, gray=dotted quarter grid)", solid)
zoom = draw_panel(1800, 420, 0, 16.0, "ZOOM 0-16s RIFF PANEL", solid + quart_marks)
cutx = int((CUT - 0) / 32.0 * 1800)
cv2.line(overview, (cutx, 0), (cutx, 419), (0, 0, 0), 3)
cv2.line(zoom, (0, 419), (1799, 419), (0, 0, 0), 2)
cv2.imwrite(r"C:\Users\Alfred\Motion Design\projects\planova-launch\audio\onset-check.png",
            np.vstack([overview, zoom]))
print("wrote onset-check.png (2 panels)")
