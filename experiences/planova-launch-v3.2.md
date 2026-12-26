# Planova AI v3.2 — Final Lessons & Pipeline Carry-Over

Verified lessons from the `planova-launch` v3.0 → v3.2 production cycle (final approved master, Drive-backed).

## A. Video Craft & Render Lessons (`planova-launch` v3.0 → v3.2)

1. **Guided Macro Camera + Physical Transitions**
   - **Context:** Full-frame static UI beats read like flat pitch-deck slides; naked polarity cuts jarred between beats.
   - **Fix:** Open UI beats tight (`1.7x–2.0x`), bridge polarity flips with glowing cobalt scanline wipes (`01`/`02` badges) + skeleton shimmer sweeps, drive UI clicks/drags with a sharp pointer cursor (reserving the 3D orb strictly for hero brand beats), and hold `1.0x` wide reveals `>= 0.6s`.
   - **Rule:** Never cut naked between polarities or park static UI layouts; guide the eye macro → micro → wide `1.0x` hold.

2. **Softness Over Stiffness (Key Takeaway for Next Projects)**
   - **Context:** Overusing `expo.out` / `power4.inOut` on UI camera moves made transitions feel overly fast and stiff.
   - **Fix:** Reserve hard `expo.out` snaps strictly for Act 1 manifesto polarity hits; use silky long-tail deceleration (`power3.out` / `cubic-bezier(0.22, 1, 0.36, 1)` over `0.60–0.85s`, `power2.inOut` for pans, soft `back.out(1.2)` for UI snaps), continuous `1–2%` camera breathing drift (zero dead-stop freezes), and soft diffused shadows / subtle radial vignetting. Specific `planova-launch` note (logged, not re-rendered): Beat 02 would feel softer by pushing slightly closer onto the 3D globe and gliding out gently (`0.75–0.9s` `power3.out`) into `ADAPTIVE.` instead of snapping back.
   - **Rule:** Default UI camera choreography to silky long-tail deceleration and gentle ambient drift; keep aggressive snaps exclusively for Act 1 manifesto hits.

3. **Zero-Whoosh Audio & Headroom**
   - **Context:** Generic camera-pan and wipe whooshes cluttered the mix; tight WAV ceilings risked AAC inter-sample clipping.
   - **Fix:** Stripped all whoosh/swish cues (`24` sparse tactile clicks, `0` whooshes) and mastered via `real-sound/scripts/master.py --lufs -14 --ceiling 0.65` (`-14.01 LUFS`, `-3.74 dBTP` WAV → `-3.1 dBTP` AAC `256k`).
   - **Rule:** Ban whoosh/swish SFX on camera pans and wipes (let music carry momentum); master AAC-bound WAVs with `--ceiling 0.65` so post-mux true peak clears `<= -1.0 dBTP` on the first try.

4. **Colab Linux / Blender Gotchas**
   - **Context:** Linux Chromium rendered Unicode emoji (`🔒`) as tofu `▯`; `hf_check` flagged `text_occluded` on behind-card watermarks; Colab GPU containers lacked `/usr/share/nvidia/nvoptix.bin`, breaking `denoiser='OPTIX'`.
   - **Fix:** Use inline SVG icons only (never Unicode emoji); mark behind-card parallax watermarks with `data-layout-allow-occlusion`; run Blender 5.1.2 Cycles OPTIX at 64 adaptive samples with `use_denoising = False` (`1.76s/f` on T4); composite dark-void plates with `mix-blend-mode: screen` over `#0A1120` dark studio atmospheres; delay companion text reveals until 3D hero movement clears the landing zone (`opacity > 0` only after settle).
   - **Rule:** Validate Linux-safe inline SVGs, occlusion attributes, and 3D-to-text reveal clearance before Colab compute.

5. **Final Verified Master Specs**
   - **Context:** Post-ready approved deliverable for `planova-launch` v3.2.
   - **Fix:** `projects/planova-launch/out/planova-launch-v3.2-master.mp4` (`1920x1080`, `60 fps`, `30.709s`, `h264`, `yuv420p`, AAC `259.1 kbps @ 48 kHz`, `-14.0 LUFS`, `-3.1 dBTP` `<= -1.0 dBTP`, verified scannable QR `https://q.me-qr.com/hz7qxe2o` via OpenCV at `29.6s`). Drive backup: `G:\My Drive\Motion Design Renders\planova-launch\2026-12-27_022556\planova-launch-v3.2-master.mp4`.
   - **Rule:** Treat this master as locked; do not overwrite or re-render without explicit user request.

## B. Pipeline, Tooling & Workflow Improvements (Carry Over to Future Projects & Sticknimation)

1. **2-Stage Storyboard Gate (`wireframes/` → `lookcheck/`)**
   - **Context:** Coding full animations before checking pacing or layout wastes implementation effort and Colab compute.
   - **Fix:** Generate B&W wireframes first to catch pacing/copy/layout flaws, then capture local Lookcheck stills to catch framing clips and pill overlaps before launching cloud renders.
   - **Rule:** Keep both storyboard sign-off gates mandatory before any full-length Colab master render.

2. **Token-Budgeted Auto-Enforcement**
   - **Context:** Bloated global instructions burn context tokens in unrelated sessions.
   - **Fix:** Keep `AGENTS.md` `<= 20` lines (`17`) with a `MUST-READ` pointer; enforce creative/editing laws via `trigger: glob` (`globs: "projects/**"`) rules (`motion-craft.md`).
   - **Rule:** Scope project-specific craft laws behind `trigger: glob` so non-project chats pay zero token tax.

3. **Single-Session Multi-Plate Compute Batching**
   - **Context:** Booting separate Colab GPU VMs per 3D plate wastes boot and OptiX compile overhead.
   - **Fix:** Render multiple short Blender hero plates in ONE Colab GPU job and frame-slice locally with `ffmpeg`; rely on L4 `503` → T4 auto-fallback and verify `colab ls` is empty after every job.
   - **Rule:** Always batch Lane C plates per session and confirm zero stray VMs on exit.

4. **Surgical Upgrade & Parallel-Chat Protocol**
   - **Context:** Mixing rule edits and project builds in one chat risks stale glob context, unintended rewrites, and colliding renders/commits.
   - **Fix:** Separate rule updates from project builds into fresh chats so updated glob rules load cleanly; enforce explicit in-place surgical edits instead of rewrites; fence parallel side-chats out of `projects/`, `colab`, and `git commit` while a render is live.
   - **Rule:** One active writer per project/Colab/git session; prefer surgical in-place upgrades over rewrites.

5. **Next-Upgrade Tooling Backlog (Logged for Next Maintenance Pass)**
   - Add Unicode-emoji blocker + watermark `data-layout-allow-occlusion` check to `tools/audit-motion.py --source`.
   - Default AAC-bound mastering scripts to `--ceiling 0.65`.
   - Standardize single-`<path>` SVG QR helper from `src/qr_matrix.py` to keep DOM weight low.
   - Version every audio mix script per cut (`mix_<project>_vX.py`) so old SFX timestamps never leak into new cuts.
