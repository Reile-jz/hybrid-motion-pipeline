#!/usr/bin/env python3
"""Deterministic v3.2 ZERO-WHOOSH tactile SFX mixer for Planova AI.

Leaves final-mix-master.wav, final-mix-master-v3.wav, and final-mix-master-v3.1.wav untouched.
Removes ALL 10 whoosh/swish cues (whip_whoosh, wiper_whoosh) — music carries movement momentum.
Outputs audio/final-mix-v3.2.wav (48 kHz 24-bit stereo).
"""

import json
import os
import numpy as np
import soundfile as sf

BASE = os.path.dirname(os.path.abspath(__file__))
MUSIC = os.path.join(BASE, "music-slice.wav")
SFX_DIR = os.path.join(BASE, "sfx")
OUT = os.path.join(BASE, "final-mix-v3.2.wav")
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
        "ui_click",
        "click_apply",
        "toggle_snap",
        "tick_micro",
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

    cues = [
        # Beat 01: Act 1 rapid Light <-> Dark polarity slaps (dry hits)
        ("hud_tick", 0.512, -17.5),
        ("thud_rustle", 0.512, -19.0),
        ("hud_tick", 1.179, -17.5),
        ("hud_tick", 1.861, -17.5),
        ("thud_rustle", 1.861, -19.0),
        ("hud_tick", 2.517, -17.5),
        ("thud_rustle", 2.517, -19.0),
        ("hud_tick", 3.195, -17.5),
        # Beat 02: Impact bloom on riff1_slam (5.797s)
        ("impact_bloom", 5.797, -15.5),
        # Beat 03: Mechanical click on Auto-Smart Plotting (10.384s)
        ("ui_click", 10.384, -15.5),
        ("click_apply", 10.384, -17.0),
        # Beat 04: Tactile toggle snap on Focus Guard (12.98s) + subtle metric ticks
        ("toggle_snap", 12.980, -15.5),
        ("tick_micro", 13.540, -18.5),
        ("tick_micro", 14.020, -18.5),
        # Beat 05: Subtle consent pill lock ping
        ("badge_ping", 16.820, -18.0),
        # Beat 06: Approve All click (20.160s) + counter/row cascade snaps
        ("ui_click", 20.160, -15.5),
        ("badge_ping", 21.340, -18.0),
        ("ui_snap", 21.826, -18.5),
        ("ui_snap", 22.126, -18.5),
        ("ui_snap", 22.426, -18.5),
        # Beat 07: Quiet Breath (24.133-25.925s) — ONE subtle crisp tick before drop
        ("tick_micro", 25.451, -18.5),
        # Beat 08: Climax 3D 'p' morph + delayed headline snap (26.975s)
        ("logo_hit", 25.925, -15.0),
        ("logo_shine", 26.975, -16.5),
        # Beat 09: Clean QR resolve chime
        ("logo_chime", 28.640, -16.5),
    ]

    for name, t_sec, g_db in cues:
        place_peak(mix, bank[name], t_sec, g_db)

    peak = float(np.max(np.abs(mix)))
    if peak > 0.98:
        mix *= 0.95 / peak

    sf.write(OUT, mix, SR, subtype="PCM_24")
    whoosh_count = sum(1 for n, _, _ in cues if any(k in n.lower() for k in ("whoosh", "swish", "swoosh")))
    print(
        json.dumps(
            {
                "out": OUT,
                "duration_s": round(len(mix) / SR, 3),
                "music_rms_db": round(music_rms, 2),
                "cues_placed": len(cues),
                "whoosh_cues": whoosh_count,
                "peak_linear": round(float(np.max(np.abs(mix))), 4),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
