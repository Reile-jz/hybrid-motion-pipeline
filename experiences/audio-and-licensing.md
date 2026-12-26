# Audio & Licensing

## Mixkit Free Stock Music Compliance
- **Context:** Mixkit allows commercial/social video use without attribution, with two strict limits.
- **Fix:** Record title, artist, source URL, and license in `audio/CREDITS.md`; keep raw `*.mp3`/`*.wav` gitignored.
- **Rule:** Never redistribute raw Mixkit audio files and never register the finished upload with YouTube Content ID.

## Beat-Drop Alignment via Fine RMS Windowing
- **Context:** Aligning music drop visually by ear or coarse 2 s windows misses the click hit.
- **Fix:** Scan 150 ms RMS windows around the transition (e.g., `67.15 s` RMS jump `0.093 → 0.352`) and set slice start to `drop_s - click_t` (`65.07 s` for `2.08 s` click).
- **Rule:** Always slice music mathematically to the hero click/reveal timestamp.

## `earshot` Local Safety (8 GB RAM)
- **Context:** Unbounded threads or model extras risk OOM on an 8 GB workstation.
- **Fix:** Always set `$env:EARSHOT_THREADS="2"`, generate SFX sequentially, and use base mode only (`earshot make`).
- **Rule:** Never raise `EARSHOT_THREADS`, never download models, and never call `earshot measure`.

## `master.py` Args & AAC Inter-Sample Overshoot
- **Context:** `master.py` rejected `-o` (takes positional `input [output]`); a `-2.27 dBTP` WAV clipped to `+0.3 dBTP` after AAC `192k` encode.
- **Fix:** Run `master.py final-mix.wav final-mix-master.wav --lufs -14.0 --ceiling 0.62 --max-tp -3.0` and mux with `-c:a aac -b:a 256k`.
- **Rule:** Leave `>= 2 dB` true-peak headroom before AAC encoding, then run `tools/audit-motion.py` on the final MP4 (`>= 0.4 s` audio required).
