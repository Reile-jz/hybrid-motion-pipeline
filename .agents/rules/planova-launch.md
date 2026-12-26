---
trigger: glob
globs: "projects/planova-launch/**"
---
# Planova AI — blueprint-launch (LOCKED mode)

## Locked state
- Mode: **blueprint-launch**, Phase 1.5 choreography, **Option B** (paste-order default) locked in `projects/planova-launch/beat-plan.md` — that file is the single source of truth for beat anchors, frame numbers and copy. Read it; never re-derive or re-measure beats.
- Copy rule: ALL on-screen copy must be **PDF-verified** against `input/planova-deck.pdf` (via `extract_text.py` → `text-pages.json` / `text-forms.json`). Never invent or paraphrase copy; no vision — verify by extracted text only.
- QR guardrail: end-card QR (`https://q.me-qr.com/hz7qxe2o`, decode-verified) fades in at f1650; drawn pixel-crisp from `refs/p06-qr-crop.png` module grid. Do not regenerate, recolor or re-crop the QR.
- Palette: `palette.json` (v2) is locked; QR-black (#000000–#0A0A0A) and page margins were excluded from sampling — do not re-sample.
- `VISION_UNAVAILABLE`: numeric gates only; visual confirmation goes to the Human Eye/Ear Gate. Never claim to have seen a frame.

## Gate commands (run from workspace root, quoted paths, .venv python)
1. Pacing: `<cinetic-studio>/scripts/tempo.py <render>.mp4 --out pace.json --tail 1`
2. Master/audio + AV checks: `"C:\Users\Alfred\Motion Design\.venv\Scripts\python.exe" "C:\Users\Alfred\Motion Design\tools\audit-motion.py"` on the mastered mix (must pass before any handoff).
3. Mastering: `<real-sound>/scripts/master.py` → target **-14.0 LUFS / <= -1.0 dBTP**.
4. SFX sit -18 dB under music (see `.agents/rules/audio-ram-guard.md` for earshot constraints).

Do not touch `projects/planova-launch/` outputs (`out/`, `audio/`) without an explicit user request.
