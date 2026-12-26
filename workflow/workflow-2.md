# workflow-2 — Motion Design Baseline (HyperFrames + Antigravity v2.43.1)

> Latest version: **2** (append-only; supersedes `workflow-1.md`).
> Changes from `workflow-1`: HyperFrames project-local skills as primary engine, `cinetic-studio` scoped to direction/camera/lettering/`tempo.py` only, Antigravity v2.43.1 `/plan` + `/compact` cadence, `workflow/colab-render.md` moved out of deprecated `.agents/workflows/`.
> Load **only** the skill listed for the active step. Open `experiences/` **only** when stuck or confirming a pitfall. Use `/plan` before multi-file builds and `/compact` between major phases.

## Step 1 — Scope & Direction
- **Think:** Subject, aspect, fps, duration, real UI refs, banned tells, AND motion craft rules (1 persistent anchor baton across cuts, macro↔micro scale swings, watermark/blueprint staging instead of repeated top slide headers, polarity whip-cuts, no dead holds `> 1.5s`).
- **Load only:** `.agents/skills/start-motion-design/SKILL.md` (+ `.agents/skills/cinetic-studio/SKILL.md` for direction/camera/lettering ONLY — never Remotion templates).
- **Exit:** `projects/<slug>/SPEC.md` (or `beat-plan.md`) locked with beat table & palette tokens.
- **If stuck / confirm:** `experiences/branding-and-qr.md`

## Step 2 — Engine & Scene Build
- **Think:** Scene boundaries, anchor-baton morphs, type scale (`>= 26px` UI / `>= 44px` headlines), deterministic GSAP/HTML timelines, local vendored assets, and `blueprint-kinetic-flow` Buttery Motion & Anti-Slop Contract (camera rig drift, momentum-matched cut handoffs, 3-plane backgrounds, zero AI slop).
- **Load only:** `.agents/skills/hyperframes/SKILL.md` + `.agents/skills/blueprint-kinetic-flow/SKILL.md` (Buttery Motion Contract; + `hyperframes-cli` / `hyperframes-registry` if reusing blocks; + `media-use` only if placing external media; + `impeccable` / `emil-design-eng` / `choreograph` on demand in Step 2 only for surface craft, anti-slop & stagger choreography — ignore web-app motion restraint).
- **Exit:** `hyperframes lint --json` = `0 errors, 0 warnings` (or Skia self-check passes).
- **If stuck / confirm:** `experiences/hyperframes-layout.md`

## Step 3 — Licensed Audio & SFX
- **Think:** Postable music mood, exact beat-drop sync to hero reveal, SFX at `-18 dB` under music, license limits.
- **Load only:** `.agents/skills/real-sound/SKILL.md` and `.agents/skills/earshot/SKILL.md` (`EARSHOT_THREADS=2`, base only, sequential).
- **Exit:** `audio/CREDITS.md` + `audio/final-mix-master.wav` passing `tools/audit-motion.py` (`-14.0 LUFS`, `<= -1.0 dBTP`).
- **If stuck / confirm:** `experiences/audio-and-licensing.md`

## Step 4 — Cloud Render & Drive Save
- **Think:** CPU runtime, clean bundle (raw audio excluded unless `-AudioMode muxed`), stage download locally before copying to Drive, auto-stop VM.
- **Load only:** `workflow/colab-render.md` (run `tools/colab-render.ps1 -Project <slug> -Renderer auto -AudioMode none`).
- **Exit:** `SAVED=G:\My Drive\Motion Design Renders\<slug>\<timestamp>\` + `STOPPED=`.
- **If stuck / confirm:** `experiences/cloud-render.md`

## Step 5 — Mux, Gates & Visual QC
- **Think:** AAC `256k` mux, true-peak headroom, QR decode on final H.264 frame, 8-frame `qa-strip.png`, `tempo.py --tail 1`.
- **Load only:** none (run `mux_video.py`, `tools/audit-motion.py`, `tempo.py --tail 1`, OpenCV QR check).
- **Exit:** `OVERALL: PASS` (`-14.0 ±1.0 LUFS`, `<= -1.0 dBTP`) + clean `qa-strip.png` + tempo check + QR decode match.
- **If stuck / confirm:** `experiences/cloud-render.md`, `experiences/branding-and-qr.md`

## Step 6 — Human Gate & Log Learnings
- **Think:** Muted phone-width playback + headphone sync check; append 3-line entries to `experiences/<topic>.md` only if a new real pitfall/fix occurred.
- **Load only:** none.
- **Exit:** Final MP4 + `qa-strip.png` delivered; `experiences/<topic>.md` updated only on new verified pitfalls.
