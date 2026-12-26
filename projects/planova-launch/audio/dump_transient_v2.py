#!/usr/bin/env python3
"""Step 1 raw transient dump (no forced grid labels): 0-22 s, high-res flux.

Goal: find true eighth-note D-D-D / A-A-A triad spacing (~0.31-0.36 s), the real
E downbeats (riff1 vs riff2 bar starts), and count the opening muted pulses.
Prints bands separately for the CD/worker to curate from MEASURED data only.
"""
import wave
import numpy as np
from scipy.signal import stft

WAV = r"C:\Users\Alfred\Motion Design\projects\planova-launch\audio\full-48k.wav"
SR = 48000

with wave.open(WAV, "rb") as w:
    n = w.getnframes()
    audio = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768.0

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


def peaks(env_flux, min_gap_ms=140, sens=1.3, tmax=22.0):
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

print("=== LOW-MID (80-450 Hz) chord slams, 0-22 s ===")
for i in peaks(lowmid):
    print("%7.3f f=%4d norm=%.3f" % (t[i], round(t[i] * 60), lowmid[i] / lowmid.max()))

print("=== HIGH (2-8 kHz) ticks/picks/snares, 0-12 s ===")
for i in peaks(high, min_gap_ms=100, tmax=12.0):
    print("%7.3f f=%4d norm=%.3f" % (t[i], round(t[i] * 60), high[i] / high.max()))

print("=== VOCAL (500-3500 Hz) jumps, 15-22 s ===")
for i in peaks(vocal, min_gap_ms=120, sens=1.2):
    if 15.0 <= t[i] <= 22.0:
        print("%7.3f f=%4d norm=%.3f" % (t[i], round(t[i] * 60), vocal[i] / vocal.max()))

# BPM from E-to-E spacing candidates
print("=== BPM candidates from big lowmid slams ===")
big = [i for i in peaks(lowmid) if lowmid[i] / lowmid.max() > 0.75]
times = [t[i] for i in big]
print("big slams:", ["%.3f" % x for x in times[:20]])
for a in range(len(times)):
    for b in range(a + 1, len(times)):
        d = times[b] - times[a]
        if 4.5 < d < 6.5:
            print("pair %.3f->%.3f  d=%.3f  implied BPM(bar=4 beats)=%.2f  (2-bar=%.2f)" % (
                times[a], times[b], d, 240.0 / d, 480.0 / d))
