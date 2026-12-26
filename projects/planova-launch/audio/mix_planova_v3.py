#!/usr/bin/env python3
"""Deterministic v3 transient-locked SFX mixer for Planova AI (Tactile Kinetic Precision).

Never overwrites v2 final-mix.wav or final-mix-master.wav.
Reads music-slice.wav (48 kHz stereo) + existing audio/sfx/*.wav, normalizes each SFX
to music RMS and places peaks dead-on beat-plan-v3.md timestamps (-18 dB base under music).
Outputs audio/final-mix-v3.wav (48 kHz 24-bit stereo) for real-sound/scripts/master.py.
"""

import json
import os
import numpy as np
import soundfile as sf

BASE = os.path.dirname(os.path.abspath(__file__))
MUSIC = os.path.join(BASE, "music-slice.wav")
SFX_DIR = os.path.join(BASE, "sfx")
OUT = os.path.join(BASE, "final-mix-v3.wav")
SR = 48000


def load_stereo(path: str) -> np.ndarray:
    data, sr = sf.read(path, dtype="float32", always_2d=True)
    if sr != SR:
        x_old = np.linspace(0, 1, len(data))
        n_new = int(round(len(data) * SR / sr))
        x_new = np.linspace(0, 1, n_new)
        data = np.stack(
            [np.interp(x_new, x_old, data[:, c]) for c in range(data.shape[1])], axis=1
        ).astype(np.float32)
    if data.shape[1] == 1:
        data = np.repeat(data, 2, axis=1)
    elif data.shape[1] > 2:
        data = data[:, :2]
    return data


def rms_db(sig: np.ndarray) -> float:
    return float(20.0 * np.log10(np.sqrt(np.mean(sig ** 2) + 1e-12)))


def place_peak(mix: np.ndarray, sfx: np.ndarray, target_s: float, gain_db: float) -> None:
    mono = np.mean(np.abs(sfx), axis=1)
    peak_idx = int(np.argmax(mono))
    start = int(round(target_s * SR)) - peak_idx
    amp = 10.0 ** (gain_db / 20.0)
    src_s = max(0, -start)
    dst_s = max(0, start)
    copy_len = min(len(sfx) - src_s, len(mix) - dst_s)
    if copy_len > 0:
        mix[dst_s : dst_s + copy_len] += sfx[src_s : src_s + copy_len] * amp


def main() -> None:
    music = load_stereo(MUSIC)
    mix = music.copy()
    music_rms = rms_db(music)

    needed = [
        "hud_tick",
        "thud_rustle",
        "impact_bloom",
        "wiper_whoosh",
        "ui_click",
        "click_apply",
        "whip_whoosh",
        "slam_drop",
        "card_thump",
        "tick_micro",
        "toggle_snap",
        "badge_ping",
        "ui_snap",
        "logo_hit",
        "logo_shine",
        "logo_chime",
    ]
    bank = {}
    for name in needed:
        p = os.path.join(SFX_DIR, f"{name}.wav")
        if not os.path.isfile(p):
            raise FileNotFoundError(f"Missing SFX: {p}")
        w = load_stereo(p)
        cur = rms_db(w)
        bank[name] = w * (10.0 ** ((music_rms - cur) / 20.0))

    # v3 Cue Sheet locked strictly to beat-plan-v3.md & polished compositions
    cues = [
        # Beat 01: Act 1 rapid Light <-> Dark polarity slaps
        ("hud_tick", 0.512, -17.5),
        ("thud_rustle", 0.512, -19.0),
        ("hud_tick", 1.179, -17.5),
        ("hud_tick", 1.861, -17.5),
        ("thud_rustle", 1.861, -19.0),
        ("hud_tick", 2.517, -17.5),
        ("thud_rustle", 2.517, -19.0),
        ("hud_tick", 3.195, -17.5),
        # Beat 02: 3D orb pop-out on riff1_slam + drafting wiper into Beat 03
        ("impact_bloom", 5.797, -15.5),
        ("wiper_whoosh", 6.620, -16.5),
        # Beat 03: Schedule Calendar click on 10.384s + reflow whoosh + slam handoff
        ("ui_click", 10.384, -15.5),
        ("click_apply", 10.384, -17.0),
        ("whip_whoosh", 10.500, -17.5),
        ("slam_drop", 11.040, -17.0),
        # Beat 04: Focus Studio entry, count-ups, Focus Guard toggle snap, ping
        ("card_thump", 11.680, -17.5),
        ("tick_micro", 12.357, -18.0),
        ("tick_micro", 13.008, -18.0),
        ("toggle_snap", 13.669, -15.5),
        ("badge_ping", 14.485, -18.0),
        # Beat 05: Wellness Check slider glide + lock ping
        ("wiper_whoosh", 15.771, -19.5),
        ("badge_ping", 16.880, -17.5),
        # Beat 06: Professor Side UI drop, Approve All click, cascade snaps, 38/38 ping
        ("slam_drop", 18.176, -16.5),
        ("ui_click", 20.160, -15.5),
        ("ui_snap", 20.420, -18.5),
        ("ui_snap", 20.700, -18.5),
        ("ui_snap", 21.000, -18.5),
        ("badge_ping", 21.483, -18.0),
        # Beat 07: Quiet Breath (24.133-25.925s) — ONE subtle crisp tick before drop
        ("tick_micro", 25.451, -18.5),
        # Beat 08: Climax 3D 'p' morph + late vocal drop shine
        ("logo_hit", 25.925, -15.0),
        ("logo_shine", 26.693, -16.5),
        # Beat 09: Clean QR resolve chime
        ("logo_chime", 28.640, -16.5),
    ]

    for name, t_sec, g_db in cues:
        place_peak(mix, bank[name], t_sec, g_db)

    peak = float(np.max(np.abs(mix)))
    if peak > 0.98:
        mix *= 0.95 / peak

    sf.write(OUT, mix, SR, subtype="PCM_24")
    print(
        json.dumps(
            {
                "out": OUT,
                "duration_s": round(len(mix) / SR, 3),
                "music_rms_db": round(music_rms, 2),
                "cues_placed": len(cues),
                "peak_linear": round(float(np.max(np.abs(mix))), 4),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
