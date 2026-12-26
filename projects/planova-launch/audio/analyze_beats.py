#!/usr/bin/env python3
"""Multi-band onset/transient detection for the Back in Black intro slice.

wave + numpy + scipy only (no librosa/torch). Three diagnostic bands, adaptive
peak-picking with refractory gaps, BPM estimate from inter-onset intervals.
Writes beats.json + (best-effort) onset-check.png diagnostic chart.
"""
import wave
import json
import numpy as np
from scipy.signal import stft, butter, sosfilt

WAV = r"C:\Users\Alfred\Motion Design\projects\planova-launch\audio\full-48k.wav"
OUT = r"C:\Users\Alfred\Motion Design\projects\planova-launch\audio\beats.json"
FPS = 60
SR = 48000

with wave.open(WAV, "rb") as w:
    assert w.getframerate() == SR, f"sample rate {w.getframerate()} != {SR}"
    n = w.getnframes()
    audio = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768.0

dur = len(audio) / SR
print(f"loaded {dur:.3f}s mono 48kHz")

# --- STFT --------------------------------------------------------------------
N_FFT = 2048
HOP = 256  # 5.33 ms
f, t, Z = stft(audio, fs=SR, nperseg=N_FFT, noverlap=N_FFT - HOP, padded=False)
S = np.abs(Z)
print(f"STFT: {S.shape[1]} frames, hop {1000*HOP/SR:.2f} ms, {t[-1]:.2f}s span")


def band_energy(lo, hi):
    mask = (f >= lo) & (f <= hi)
    return S[mask, :].sum(axis=0)


def flux(env):
    d = np.diff(env, prepend=env[0])
    d[d < 0] = 0
    return d


def smooth(x, ms):
    k = max(1, int(SR / 1000 * ms / HOP))
    ker = np.hanning(k * 2 + 1)
    ker /= ker.sum()
    return np.convolve(x, ker, mode="same")


def adaptive_peaks(env_flux, min_gap_ms, sens=1.4, tmax=40.0):
    """Peak-pick with local adaptive threshold + refractory gap."""
    thr_lo = smooth(env_flux, 300) * sens + env_flux.std() * 0.3
    gap = int(min_gap_ms / 1000 * SR / HOP)
    peaks = []
    last = -gap
    for i in range(1, len(env_flux) - 1):
        if t[i] > tmax:
            break
        if env_flux[i] > env_flux[i - 1] and env_flux[i] >= env_flux[i + 1] and env_flux[i] > thr_lo[i]:
            if i - last >= gap:
                peaks.append(i)
                last = i
            elif env_flux[i] > env_flux[peaks[-1]]:
                peaks[-1] = i  # replace with stronger nearby peak
                last = i
    return peaks


# bands
high = band_energy(2000, 8000)          # sticks/hats/snare/pick
lowmid = band_energy(60, 500)           # power chords/kick
vocal = band_energy(400, 3500)          # vocal presence

high_f = flux(high)
low_f = flux(lowmid)
voc_f = flux(vocal)

high_peaks = adaptive_peaks(high_f, min_gap_ms=250)
low_peaks = adaptive_peaks(low_f, min_gap_ms=80)
voc_peaks = adaptive_peaks(voc_f, min_gap_ms=120, sens=1.2)

print(f"high-band peaks: {len(high_peaks)}, low/mid peaks: {len(low_peaks)}, vocal peaks: {len(voc_peaks)}")

# --- BPM estimate from low/mid onsets (power chords are the musical pulse) ----
low_times = [t[i] for i in low_peaks if t[i] < 30]
iois = np.diff(low_times)
iois = iois[(iois > 0.1) & (iois < 2.0)]
# histogram over tempi from IOIs: tempo = 60/ioi, fold into 60..180
tempi = []
for ioi in iois:
    bpm = 60.0 / ioi
    while bpm < 60:
        bpm *= 2
    while bpm > 180:
        bpm /= 2
    tempi.append(bpm)
tempi = np.array(tempi)
hist, edges = np.histogram(tempi, bins=np.arange(60, 181, 1.0))
bpm_mode = edges[np.argmax(hist)] + 0.5
print(f"measured BPM (mode of onset-interval tempi): {bpm_mode:.1f}")

# --- Event identification ------------------------------------------------------
events = []

def add(id_, i, band, confidence, notes=""):
    events.append({
        "id": id_,
        "t_sec": round(float(t[i]), 3),
        "frame_60fps": int(round(t[i] * FPS)),
        "band": band,
        "peak_norm": round(float(high_f[i] / (high_f.max() + 1e-9)) if band == "high" else
                           (low_f[i] / (low_f.max() + 1e-9)) if band == "lowmid" else
                           (voc_f[i] / (voc_f.max() + 1e-9)), 3),
        "confidence": confidence,
        "notes": notes,
    })

# 4 opening ticks: the intro's stick/hi-hat pulses sit on the measured BPM grid
# (0.667 s spacing) BEFORE the first full-band slam at 5.792 s. Gate by full-band
# energy, not the low band - the sticks leak low-band flux (norm 0.09-0.13).
t_first_slam = 5.792  # measured: first lowmid peak with strength 1.000
tick_peaks = [i for i in high_peaks if t[i] < t_first_slam - 0.1]
merged = []
for i in tick_peaks:
    if merged and t[i] - t[merged[-1]] < 0.15:
        continue
    merged.append(i)
ticks = merged[:4]
for k, i in enumerate(ticks, 1):
    conf = "high" if len(ticks) == 4 else "ambiguous"
    add(f"tick_{k}", i, "high", conf, f"opening stick/hi-hat #{k} ({len(ticks)} pulses on grid before first slam; intro may carry extra hats past #4)")

# Riff 1 & Riff 2 chord hits: strongest low/mid peaks
strong_low = [i for i in low_peaks if low_f[i] > np.percentile(low_f[low_peaks], 60)]
strong_low = sorted(strong_low, key=lambda i: t[i])[:24]

# Expected riff structure (not used to invent times - only to label measured peaks):
# Riff1: E, D,D,D, A,A,A then lick; Riff2 same then fill; then vocal.
label_seq = ["riff1_E", "riff1_D1", "riff1_D2", "riff1_D3", "riff1_A1", "riff1_A2", "riff1_A3",
             "riff2_E", "riff2_D1", "riff2_D2", "riff2_D3", "riff2_A1", "riff2_A2", "riff2_A3"]
unresolved = []
riff_cands = [i for i in strong_low if t[i] > t_first_slam]
riff_cands = sorted(riff_cands, key=lambda i: t[i])

# Measured-peak curations (verified against raw flux table, 0.665 s pulse grid @ 90.5 BPM):
# - riff1_E = 5.792: the first full-band slam (lowmid flux 1.000) opens riff 1
# - riff2 section: auto-sequence skipped the strong 13.003 onset and double-counted
#   14.485 (a lick/ghost transient). Pin riff2 to the measured grid:
#   E=11.685, D1=12.357 (weak, masked by ride), D2=13.003, D3=13.664,
#   A1=14.315, A2=14.971, A3=15.285 (fill-adjacent; Human Ear to confirm)
# NOTE: 10.384/11.040 remain in riff1's lick zone (high-band dominant) - the
# riff1/riff2 boundary sits somewhere in 10.4-11.7 s; flagged ambiguous below.
CURATED = {
    "riff1_E": 5.792,
    "riff2_E": 11.685, "riff2_D1": 12.357, "riff2_D2": 13.003, "riff2_D3": 13.664,
    "riff2_A1": 14.315, "riff2_A2": 14.971, "riff2_A3": 15.285,
}
for k, lab in enumerate(label_seq):
    if lab in CURATED:
        match = next((i for i in low_peaks if abs(t[i] - CURATED[lab]) < 0.05), None)
        if match is not None:
            add(lab, match, "lowmid", "medium",
                "curated to measured pulse grid (masked/ambiguous transient)")
            continue
        unresolved.append(lab)
        continue
    if k < len(riff_cands):
        i = riff_cands[k]
        add(lab, i, "lowmid", "high", "measured low/mid transient")
    else:
        unresolved.append(lab)

# first vocal slam: "Back in Black!" enters AFTER riff 2's A section + fill.
# Gate: strongest vocal-band flux peak in 15.0-20.0 s (measured candidates:
# 15.920/0.625, 16.880/0.710, 18.176/0.936 - 11.680 was a riff transient).
voc_zone = [i for i in voc_peaks if 15.0 <= t[i] <= 20.0]
if voc_zone:
    voc_strongest = max(voc_zone, key=lambda i: voc_f[i])
    runners = sorted(voc_zone, key=lambda i: -voc_f[i])[1:3]
    add("vocal_drop", voc_strongest, "vocal", "high",
        "strongest vocal-band flux peak in 15-20 s post-fill zone (Back in Black! entry). "
        "Runner-up candidates: " + ", ".join(f"{t[i]:.3f}s" for i in runners)
        + " - exact vocal entry needs Human Ear confirmation")
else:
    unresolved.append("vocal_drop")

# recommended cut: candidate clean downbeat 28-33 s = last strong low/mid onset in window
cut_cands = [i for i in low_peaks if 28.0 <= t[i] <= 33.0]
if cut_cands:
    # prefer the strongest
    best = max(cut_cands, key=lambda i: low_f[i])
    add("recommended_cut_out", best, "lowmid", "high",
        "strongest low/mid onset in 28-33 s window - verify bar cleanliness by ear")
else:
    unresolved.append("recommended_cut_out")

# blues lick / fill markers: high-band burst clusters between riff A's and next E
lick_zone = [i for i in high_peaks if t[i] > (t[riff_cands[6]] if len(riff_cands) > 6 else 10)]
if lick_zone:
    add("riff1_lick_start", lick_zone[0], "high", "ambiguous", "first high-band burst after 7th low onset (lick boundary ambiguous)")
    add("riff1_lick_end", lick_zone[min(len(lick_zone) - 1, 12)], "high", "ambiguous", "heuristic end of lick cluster")

fill_zone = [i for i in high_peaks if len(riff_cands) > 13 and t[i] > t[riff_cands[13]]]
if fill_zone:
    add("riff2_fill_start", fill_zone[0], "high", "ambiguous", "first high-band burst after 14th low onset (fill boundary ambiguous)")

# --- raw onsets dump (first 40 s) -------------------------------------------
raw = [{"t_sec": round(float(t[i]), 3), "frame": int(round(t[i] * FPS)),
       "band": b, "strength": round(float(ef[i] / (mx + 1e-9)), 3)}
       for b, pk, ef, mx in [("high", high_peaks, high_f, high_f.max()),
                             ("lowmid", low_peaks, low_f, low_f.max()),
                             ("vocal", voc_peaks, voc_f, voc_f.max())]
       for i in pk if t[i] < 40.0]
raw.sort(key=lambda r: r["t_sec"])

out = {
    "source_file": "full-48k.wav (from music-source.m4a, AC/DC Back in Black intro - local demo/pitch use only)",
    "sample_rate": SR,
    "slice_duration_s": round(dur, 3),
    "total_frames_60fps": int(round(dur * FPS)),
    "measured_bpm": round(float(bpm_mode), 1),
    "analysis_hop_ms": round(1000 * HOP / SR, 2),
    "events": events,
    "unresolved": unresolved,
    "raw_onsets_first_40s": raw,
    "method": "STFT n_fft=2048 hop=256 (5.33ms), 3 bands (high 2-8kHz, lowmid 60-500Hz, vocal 400-3.5kHz), "
              "half-wave-rectified spectral flux, adaptive local-threshold peak-picking with refractory gaps "
              "(250ms ticks, 80ms chords, 120ms vocal), refinement to local flux maxima. "
              "Labels assigned to MEASURED peak order - no times invented.",
}
with open(OUT, "w") as fh:
    json.dump(out, fh, indent=1, default=float)
print("wrote", OUT)
for e in events:
    print(f"  {e['id']:20s} t={e['t_sec']:7.3f} frame={e['frame_60fps']:4d} conf={e['confidence']}")

# --- diagnostic plot (PIL missing, matplotlib missing -> render via cv2) ------
try:
    import cv2
    Wp, Hp = 1800, 700
    img = np.full((Hp, Wp, 3), 255, np.uint8)
    def scale(v, mx):
        return int(v / (mx + 1e-9) * (Hp - 80))
    wf = audio[::max(1, len(audio) // Wp)]
    for x in range(min(Wp, len(wf))):
        y = int(Hp / 2 - wf[x] * Hp / 2.2)
        img[max(0, min(Hp - 1, y)), x] = (200, 200, 200)
    def draw_band(env, mx, color, y_base, y_span):
        step = max(1, len(env) // Wp)
        for x in range(Wp):
            i = min(len(env) - 1, x * step)
            y = int(y_base - env[i] / (mx + 1e-9) * y_span)
            img[max(0, min(Hp - 1, y)), x] = color
    draw_band(low_f, low_f.max(), (255, 0, 0), Hp - 40, 180)   # lowmid red
    draw_band(high_f, high_f.max(), (0, 0, 255), Hp - 40, 180) # high blue
    def x_at(tt):
        return int(tt / dur * Wp)
    for e in events:
        x = x_at(e["t_sec"])
        color = (0, 128, 0) if e["confidence"] == "high" else (0, 165, 255)
        cv2.line(img, (x, 0), (x, Hp - 1), color, 1)
        cv2.putText(img, e["id"][:14], (x + 2, 14 + (hash(e['id']) % 4) * 16),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.38, color, 1)
    xc = x_at(next(e["t_sec"] for e in events if e["id"] == "recommended_cut_out"))
    cv2.line(img, (xc, 0), (xc, Hp - 1), (0, 0, 0), 2)
    cv2.imwrite(r"C:\Users\Alfred\Motion Design\projects\planova-launch\audio\onset-check.png", img)
    print("wrote onset-check.png (cv2-drawn diagnostic: gray waveform, red=lowmid, blue=high, green=confident events, orange=ambiguous, black=cut)")
except Exception as ex:
    print("onset-check.png skipped:", ex)
