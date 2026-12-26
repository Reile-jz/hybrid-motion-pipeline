"""Mix music (31.931 s intro-slice) + earshot SFX at placements from sfx-manifest.json.

SFX sit at -18 dB under music peak. Deterministic, soundfile + numpy only.
"""
import json
import os
import numpy as np
import soundfile as sf

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUD = os.path.join(BASE, "audio")
SR = 48000
FPS = 60.0
TOTAL_FRAMES = 1916
TOTAL_SAMPLES = int(round((TOTAL_FRAMES / FPS) * SR))


def main():
    music, msr = sf.read(os.path.join(AUD, "intro-slice.wav"))
    assert msr == SR, f"music sr {msr}"
    if music.ndim == 1:
        music = np.stack([music, music], axis=1)
    if len(music) < TOTAL_SAMPLES:
        pad = np.zeros((TOTAL_SAMPLES - len(music), 2), dtype=music.dtype)
        music = np.vstack([music, pad])
    else:
        music = music[:TOTAL_SAMPLES]

    mus_peak = float(np.abs(music).max())
    sfx_gain = 10 ** ((20 * np.log10(mus_peak + 1e-9) - 18.0) / 20.0)

    manifest = json.load(open(os.path.join(AUD, "sfx", "sfx-manifest.json"), encoding="utf-8"))
    mix = music.copy().astype(np.float64)
    log = []
    for item in manifest["sfx"]:
        path = os.path.join(AUD, "sfx", item["file"])
        d, sr = sf.read(path)
        if d.ndim == 1:
            d = np.stack([d, d], axis=1)
        assert sr == SR, f"SFX {item['file']} sr={sr} != {SR}"
        d = d / (np.abs(d).max() + 1e-9) * sfx_gain
        n = len(d)
        for fr in item["target_frames"]:
            i0 = int(round((fr / FPS) * SR))
            if i0 >= len(mix):
                continue
            n_fit = min(n, len(mix) - i0)
            mix[i0:i0 + n_fit] += d[:n_fit]
        log.append(f"{item['file']:20s} x{len(item['target_frames'])}")

    out = os.path.join(AUD, "final-mix.wav")
    sf.write(out, np.clip(mix, -1.0, 1.0), SR, subtype="PCM_16")
    peak = float(np.abs(mix).max())
    print(f"final-mix.wav ({TOTAL_SAMPLES / SR:.3f}s) | peak {20 * np.log10(peak + 1e-9):.2f} dBFS | sfx_gain {sfx_gain:.4f}")
    for line in log:
        print(" placed:", line)


if __name__ == "__main__":
    main()
