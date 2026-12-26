---
trigger: model_decision
description: "Apply when generating SFX, mixing audio, or running earshot/ffmpeg/mastering commands."
---
# Audio & RAM guard

- `EARSHOT_THREADS=2` always — 8 GB RAM machine. Never raise it, never run parallel earshot jobs.
- earshot is **BASE ONLY**: no model downloads, no `[listen]` / `earshot measure` extras, never install the bare PyPI `earshot`. If a check needs listening numbers, use what the base CLI already prints (LUFS, peak, clean/audit lines).
- Mastering target: **-14.0 LUFS integrated, true peak <= -1.0 dBTP**, via `<real-sound>/scripts/master.py`. Never master with bare `ffmpeg -af loudnorm` as a final pass.
- SFX sit **-18 dB under music** in motion-video mixes (workspace mastering invariant; see `AGENTS.md` and the `real-sound` skill).
- Verify every rendered/mixed audio file with `tools/audit-motion.py` (ebur128 needs >= 0.4 s of audio) before reporting success.
- Quote `"C:\Users\Alfred\Motion Design"` and use `"C:\Users\Alfred\Motion Design\.venv\Scripts\python.exe"` in every command.
