# workflow-3 — Motion Design Baseline (HyperFrames + Three.js + Blender 5.1 Cycles + Storyboard Gate)

> Latest version: **3** (append-only; supersedes `workflow-2.md`).
> Changes from `workflow-2`: adds 3-lane compute routing (Lane A HyperFrames CPU, Lane B Three.js WebGL L4 GPU, Lane C Blender 5.1 Cycles OptiX L4 GPU hero plates), mandatory Step 1.5 `STORYBOARD/` visual approval gate before polish/render, `tools/capture-storyboard.py`, and CPU + `crf 20` default download sizing.
> Load **only** the skill listed for the active step and lane. Pure 2D/CSS jobs MUST NEVER load Three.js or Blender skills. Open `experiences/` **only** when stuck or confirming a pitfall. Use `/plan` before multi-file builds and `/compact` between major phases.

## Step 1 — Scope, Direction & Render Lane Selection
- **Think:** Subject, aspect, fps (`30` preview / `60` master), duration, real UI refs, banned tells, motion craft rules (1 persistent anchor baton, macro↔micro scale swings, watermark/blueprint staging, polarity whip-cuts, no dead holds `> 1.5s`), and pick **one primary render lane**:
  - **Lane A — HyperFrames 2D/CSS/SVG/GSAP:** CPU runtime + `crf 20` (~12–15 MB MP4). Best for kinetic type, UI demos, and vector explainers.
  - **Lane B — Three.js WebGL (DEFERRED):** Parked in `_archive/skills-deferred/` (SwiftShader/llvmpipe-locked on Colab headless Chromium). Do not load unless Colab exposes NVIDIA Vulkan/EGL ICDs.
  - **Lane C — Blender 5.1 Headless Cycles OptiX hero plates → HyperFrames composite:** L4 GPU (`24 GB VRAM`, fallback T4). **Strict engine & speed rule:** Cycles CUDA/OptiX compute ONLY (never EEVEE headless); set `scene.cycles.use_denoising = False` with `64` adaptive GPU samples (`scene.cycles.use_adaptive_sampling = True`, `scene.cycles.max_bounces = 4`) — Colab GPU containers lack `/usr/share/nvidia/nvoptix.bin` for `OPTIX` denoising and CPU `OPENIMAGEDENOISE` is slow on 2 vCPUs. Export PNG sequence or MP4 plates, then composite UI/type in HyperFrames.
- **Load only:** `.agents/skills/start-motion-design/SKILL.md` (+ `.agents/skills/cinetic-studio/SKILL.md` for direction/camera/lettering ONLY — never Remotion templates).
- **Exit:** `projects/<slug>/SPEC.md` (or `beat-plan.md`) locked with render lane (`A`/`B`/`C`), beat table, and palette tokens.
- **If stuck / confirm:** `experiences/branding-and-qr.md`

## Step 1.5 — Two-Stage Visual Storyboard Gate (MANDATORY)
- **Think:** Lock layout & motion intent in cheap B&W sketches first, then catch Z-clipping, occlusion, stuck elements, and weak contrast in rendered stills BEFORE spending Colab compute.
- **Step 1.5a — `STORYBOARD/wireframes/` (Simple B&W Sketch Gate):** Place ultra-simple B&W layout wireframes (hand-drawn by user OR minimal SVG/HTML wireframes showing box placement, typography hierarchy, and camera-motion arrows) inside `projects/<slug>/STORYBOARD/wireframes/`. **Approve BEFORE writing heavy CSS/Three.js/Blender code.**
  - **3-Act & Anchor Requirement:** Every B&W wireframe set MUST explicitly map **Acts 1–3** (Manifesto Slap Hook → Macro↔Micro Living UI Proof → The Breath & Tactile Payoff) and trace the **Persistent Hero Anchor** across all cuts before Step 2 begins.
- **Step 1.5b — `STORYBOARD/lookcheck/` (Final Still Gate):** Capture 1 static hero still per beat (`01-*.png` .. `07-*.png`) + `storyboard-sheet.png` strictly inside `projects/<slug>/STORYBOARD/lookcheck/`. Zero loose preview PNGs in project root or `out/`.
  - Command: `"C:\Users\Alfred\Motion Design\.venv\Scripts\python.exe" tools/capture-storyboard.py --project <slug> --stage lookcheck --mode <hyperframes|blender>` (Lane C uses `960x540`, `16`-sample Cycles OPTIX preview spec).
- **HARD RULE:** NEVER launch a full Colab video render until the human explicitly approves `STORYBOARD/lookcheck/storyboard-sheet.png` (verify Z-layering, zero text/card clipping, zero stuck elements, background depth, and composition contrast).
- **Exit:** Human approval of `STORYBOARD/wireframes/` (before Step 2) and `STORYBOARD/lookcheck/storyboard-sheet.png` (before Step 4).

## Step 2 — Engine & Scene Build
- **Think:** Scene boundaries, anchor-baton morphs, type scale (`>= 26px` UI / `>= 44px` headlines), deterministic GSAP/Three.js timelines, local vendored assets, and `blueprint-kinetic-flow` Buttery Motion & Anti-Slop Contract.
- **Load only (by lane):**
  - **Lane A (always):** `.agents/skills/hyperframes/SKILL.md` + `.agents/skills/blueprint-kinetic-flow/SKILL.md` (+ `hyperframes-cli` / `hyperframes-registry` if reusing blocks; `media-use` only for external media; `choreograph` / `impeccable` on demand for stagger/anti-slop craft; **`emil-design-eng` is Optional — explicit UI component polish ONLY, do NOT load by default in Step 2**).
  - **Lane B (DEFERRED):** Parked in `_archive/skills-deferred/` (not loaded).
  - **Lane C (plates first, then Lane A composite):** `capybala-bpy` + `blender-51-ref` (Blender 5.1 headless Cycles OPTIX scripts; never install Blender locally on the 8 GB workstation).
- **Exit:** `hyperframes lint --json` = `0 errors, 0 warnings` + `tools/audit-motion.py --source <proj>` passes (no FAILs).
- **If stuck / confirm:** `experiences/hyperframes-layout.md`

## Step 3 — Licensed Audio & SFX
- **Think:** Postable music mood, exact beat-drop sync to hero reveal, SFX at `-18 dB` under music, license limits.
- **Load only:** `.agents/skills/real-sound/SKILL.md` and `.agents/skills/earshot/SKILL.md` (`EARSHOT_THREADS=2`, base only, sequential).
- **Exit:** `audio/CREDITS.md` + `audio/final-mix-master.wav` passing `tools/audit-motion.py` (`-14.0 LUFS`, `<= -1.0 dBTP`).
- **If stuck / confirm:** `experiences/audio-and-licensing.md`

## Step 4 — Cloud Render & Drive Save
- **Think:** Route pure HTML/CSS HyperFrames to CPU + `crf 20`; route Three.js WebGL and Blender 5.1 Cycles to L4 GPU (fallback T4); use `-Fps 30` for previews and `-Fps 60` for final master. Stage downloads locally before copying to Drive; always auto-stop VM.
- **Load only:** `workflow/colab-render.md` (run `tools/colab-render.ps1 -Project <slug> -Renderer auto -Compute auto -Crf 20 -Fps 60 -AudioMode none`).
- **Exit:** `SAVED=G:\My Drive\Motion Design Renders\<slug>\<timestamp>\` + `STOPPED=`.
- **If stuck / confirm:** `experiences/cloud-render.md`

## Step 5 — Mux, Gates & Visual QC
- **Think:** AAC `256k` mux, true-peak headroom, QR decode on final H.264 frame, 8-frame `qa-strip.png`, `tempo.py --tail 1`.
- **Load only:** none (run `tools/mux_video.py --video <mp4> --audio <wav> --out <out.mp4>`, `tempo.py --tail 1`, OpenCV QR check).
- **Exit:** `OVERALL: PASS` (`-14.0 ±1.0 LUFS`, `<= -1.0 dBTP`) + clean `qa-strip.png` + tempo check + QR decode match.
- **If stuck / confirm:** `experiences/cloud-render.md`, `experiences/branding-and-qr.md`

## Step 6 — Human Gate & Log Learnings
- **Think:** Muted phone-width playback + headphone sync check; append max-3-line entries (`Context` / `Fix` / `Rule`) to `experiences/<topic>.md` only if a new real pitfall/fix occurred.
- **Load only:** none.
- **Exit:** Final MP4 + `qa-strip.png` delivered; `experiences/<topic>.md` updated only on new verified pitfalls.
