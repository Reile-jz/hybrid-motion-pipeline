# workflow-1 — Motion Design Baseline

> Latest version: **1** (append-only; create `workflow-2.md` for upgrades, keep this file).
> Load **only** the skill listed for the active step. Open `experiences/` **only** on difficulty or when confirming a past pitfall.

## Step 1 — Scope & Direction
- **Think:** Subject, aspect (`16:9` / `9:16`), fps, duration, 1 visual rule, real UI refs, banned tells.
- **Load only:** `.agents/skills/start-motion-design/SKILL.md` (+ `cinetic-studio` for launch/ad direction).
- **Exit:** `projects/<slug>/SPEC.md` locked with beat table & palette tokens.
- **If stuck / confirm:** `experiences/branding-and-qr.md`

## Step 2 — Engine & Scene Build
- **Think:** Scene boundaries, anchor-baton morphs, type scale (`>= 26px` UI / `>= 44px` headlines), deterministic timelines, local vendored assets.
- **Load only:** `hyperframes` (+ `hyperframes-cli` / `hyperframes-registry` if reusing blocks) *or* `.agents/skills/blueprint-kinetic-flow/SKILL.md` (Skia blueprint only).
- **Exit:** `hyperframes lint --json` = `0 errors, 0 warnings` (or Skia self-check passes).
- **If stuck / confirm:** `experiences/hyperframes-layout.md`

## Step 3 — Licensed Audio & SFX
- **Think:** Postable music mood, exact beat-drop sync to hero click/reveal, SFX at `-18 dB` under music, licence limits.
- **Load only:** `.agents/skills/real-sound/SKILL.md` (music + mastering) and `.agents/skills/earshot/SKILL.md` (`EARSHOT_THREADS=2`, base only, sequential).
- **Exit:** `audio/CREDITS.md` + `audio/final-mix-master.wav` passing `tools/audit-motion.py` (`-14.0 LUFS`, `<= -1.0 dBTP`).
- **If stuck / confirm:** `experiences/audio-and-licensing.md`

## Step 4 — Cloud Render & Drive Save
- **Think:** CPU runtime, clean bundle (raw audio excluded unless `-AudioMode muxed`), auto-stop VM.
- **Load only:** `.agents/workflows/colab-render.md` (run `tools/colab-render.ps1 -Project <slug> -Renderer auto -AudioMode none`).
- **Exit:** `SAVED=G:\My Drive\Motion Design Renders\<slug>\<timestamp>\` + `STOPPED=`.
- **If stuck / confirm:** `experiences/cloud-render.md`

## Step 5 — Mux, Gates & Visual QC
- **Think:** AAC `256k` mux, true-peak headroom, QR decode on final H.264 frame, 8-frame `qa-strip.png`, `tempo.txt`.
- **Load only:** none (run `mux_video.py`, `tools/audit-motion.py`, OpenCV QR check).
- **Exit:** `OVERALL: PASS` (`-14.0 ±1.0 LUFS`, `<= -1.0 dBTP`) + clean `qa-strip.png` + QR decode match.
- **If stuck / confirm:** `experiences/cloud-render.md`, `experiences/branding-and-qr.md`

## Step 6 — Human Gate & Log Learnings
- **Think:** Muted phone-width playback + headphone sync check; capture only *new verified* lessons.
- **Load only:** none.
- **Exit:** Final MP4 + `qa-strip.png` delivered; new 3-line entries added to `experiences/<topic>.md` only if a real new pitfall/fix was found.
