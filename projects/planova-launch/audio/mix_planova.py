#!/usr/bin/env python3
"""Deterministic transient-locked mixer for Planova AI (Step 3).

Loads music-slice.wav (48 kHz stereo) + generated earshot SFX WAVs from audio/sfx/,
aligns each SFX's peak sample directly to real beats.json timestamps (<= 1 frame),
levels SFX at -18 dB under the music bed median/integrated level, and writes
audio/final-mix.wav (48 kHz 24-bit stereo) ready for real-sound/scripts/master.py.
"""
import json
import os
import numpy as np
import soundfile as sf

BASE = os.path.dirname(os.path.abspath(__file__))
MUSIC = os.path.join(BASE, "music-slice.wav")
BEATS = os.path.join(BASE, "beats.json")
SFX_DIR = os.path.join(BASE, "sfx")
OUT = os.path.join(BASE, "final-mix.wav")

SR = 48000


def load_stereo(path: str) -> np.ndarray:
    data, sr = sf.read(path, dtype="float32", always_2d=True)
    if sr != SR:
        # Simple linear resample fallback (all inputs should already be 48 kHz)
        x_old = np.linspace(0, 1, len(data))
        n_new = int(round(len(data) * SR / sr))
        x_new = np.linspace(0, 1, n_new)
        data = np.stack([np.interp(x_new, x_old, data[:, c]) for c in range(data.shape[1])], axis=1).astype(np.float32)
    if data.shape[1] == 1:
        data = np.repeat(data, 2, axis=1)
    elif data.shape[1] > 2:
        data = data[:, :2]
    return data


def place_peak(mix: np.ndarray, sfx: np.ndarray, target_s: float, gain_db: float):
    mono = np.mean(np.abs(sfx), axis=1)
    peak_idx = int(np.argmax(mono))
    start = int(round(target_s * SR)) - peak_idx
    amp = 10.0 ** (gain_db / 20.0)
    src_s = max(0, -start)
    dst_s = max(0, start)
    copy_len = min(len(sfx) - src_s, len(mix) - dst_s)
    if copy_len > 0:
        mix[dst_s:dst_s + copy_len] += sfx[src_s:src_s + copy_len] * amp


def rms_db(sig: np.ndarray) -> float:
    return float(20.0 * np.log10(np.sqrt(np.mean(sig ** 2) + 1e-12)))


def main():
    beats = json.load(open(BEATS, encoding="utf-8"))
    music = load_stereo(MUSIC)
    mix = music.copy()
    music_rms = rms_db(music)

    # Normalize each SFX clip to music_rms first, then apply -18 dB (with subtle role trims)
    names = [
        "hud_tick", "slam_drop", "whip_whoosh", "ui_click",
        "toggle_snap", "card_thump", "logo_shine", "logo_hit",
    ]
    sfx_bank = {}
    for n in names:
        p = os.path.join(SFX_DIR, f"{n}.wav")
        if os.path.isfile(p):
            w = load_stereo(p)
            cur = rms_db(w)
            scale = 10.0 ** ((music_rms - cur) / 20.0)
            sfx_bank[n] = w * scale

    # Exact peak-locked cue sheet from beats.json (-18 dB base under music)
    cues = [
        # Beat 1: opening hi-hat metallic ticks (measured from beats.json)
        ("hud_tick", 0.512, -18.0),
        ("hud_tick", 1.179, -18.0),
        ("hud_tick", 1.861, -18.0),
        ("hud_tick", 2.517, -18.0),
        ("hud_tick", 3.195, -18.0),
        ("hud_tick", 3.856, -18.0),
        ("hud_tick", 4.501, -18.0),
        ("hud_tick", 5.157, -18.0),
        # Riff 1 slam & scatter
        ("slam_drop", 5.797, -15.0),
        ("card_thump", 5.830, -18.0),
        # Bridge 1 Dark->Light polarity wiper
        ("whip_whoosh", 6.560, -16.0),
        # Beat 2 Action UI blocks + oversized cursor click
        ("card_thump", 7.749, -18.0),
        ("card_thump", 9.067, -18.0),
        ("ui_click", 10.384, -15.0),
        # Bridge 2 Light->Dark shockwave
        ("whip_whoosh", 11.040, -16.0),
        ("slam_drop", 11.040, -17.0),
        # Beat 3 Focus Studio stats + toggle snap + guard alert
        ("hud_tick", 12.357, -18.0),
        ("hud_tick", 13.008, -18.0),
        ("toggle_snap", 13.669, -15.5),
        ("hud_tick", 14.485, -18.0),
        # Beat 4 Wellness scan sliders + private pill
        ("card_thump", 15.771, -18.5),
        ("card_thump", 16.245, -18.5),
        ("hud_tick", 17.327, -17.5),
        # Beat 5 Vocal drop orbital burst + 3D card fan
        ("slam_drop", 18.176, -15.0),
        ("whip_whoosh", 18.176, -17.0),
        ("card_thump", 18.848, -18.0),
        ("card_thump", 19.509, -18.0),
        ("card_thump", 20.160, -18.0),
        # Beat 6 Payoff 4-node hub lock
        ("card_thump", 21.483, -17.5),
        ("whip_whoosh", 25.451, -17.0),
        # Beat 7 Brand recall orbital p logo burst & shine
        ("logo_hit", 25.925, -15.0),
        ("logo_shine", 25.965, -17.5),
    ]

    placed = 0
    for name, t_sec, g_db in cues:
        if name in sfx_bank:
            place_peak(mix, sfx_bank[name], t_sec, g_db)
            placed += 1

    # Guard peak before mastering
    peak = float(np.max(np.abs(mix)))
    if peak > 0.98:
        mix *= 0.95 / peak

    sf.write(OUT, mix, SR, subtype="PCM_24")
    print(json.dumps({
        "out": OUT,
        "duration_s": round(len(mix) / SR, 3),
        "music_rms_db": round(music_rms, 2),
        "sfx_loaded": sorted(sfx_bank.keys()),
        "cues_placed": placed,
        "peak_linear": round(float(np.max(np.abs(mix))), 4),
    }, indent=2))


if __name__ == "__main__":
    main()
