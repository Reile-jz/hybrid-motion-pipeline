# INDEX.md — Motion Design Workspace Catalog

- **Contracts** (`contracts/`): Frozen specs for design and audio (read-only).
- **Workflow** (`workflow/`): Versioned production baselines — always use highest `workflow-N.md` (currently `workflow-3.md`; `workflow-1.md` and `workflow-2.md` untouched). Cloud routing in `workflow/colab-render.md`.
- **Tools** (`tools/`): `audit-motion.py` (media + purity/anti-slop gate), `mux_video.py` (AAC 256k mux + audit), `capture-storyboard.py` (Step 1.5 `STORYBOARD/{wireframes,lookcheck}/` stills + contact sheet), `colab-render.ps1` (CPU/L4/T4/A100 HyperFrames/Blender runner), `watch-ci.ps1`.
- **Experiences** (`experiences/`): Lean, on-demand lessons log (read only when stuck/confirming).
- **Self-Improvement** (`self-improve/`): Append-only defect log & promotion gate (dormant).
- **Product** (`projects/`): Self-contained project folders (`STORYBOARD/`, `assets/`, `scenes/`, `audio/`).

## Local Skills (`.agents/skills/` — 14 active, STRICT lazy-load by step/lane)
> Pure 2D/CSS jobs (Lane A) MUST NEVER load Blender (`capybala-bpy`, `blender-51-ref`) skills. Lane B (`threejs-*`, 5 skills) is **deferred** and parked in `_archive/skills-deferred/` (SwiftShader/llvmpipe-locked on Colab).

- **Step 1 — Init & Direction (all lanes):**
  - `start-motion-design` — session initializer (start here).
  - `cinetic-studio` — direction, camera movement, lettering, and `tempo.py` pacing only (never Remotion templates).
- **Step 2 — Lane A: HyperFrames 2D/CSS/SVG/GSAP (CPU + crf 20):**
  - `hyperframes` — HTML/CSS/GSAP render contract.
  - `hyperframes-cli` — HyperFrames CLI (on demand).
  - `hyperframes-registry` — reusable component blocks (on demand).
  - `media-use` — external media sourcing & prep (on demand).
  - `blueprint-kinetic-flow` — Buttery Motion & Anti-Slop contract.
  - `choreograph`, `impeccable` — stagger choreography & anti-slop craft on demand (ignore web-app motion restraint).
  - `emil-design-eng` — **Optional — explicit UI component polish ONLY (do NOT load by default in Step 2; `~5.3k tok`)**.
- **Step 2 — Lane C: Blender 5.1 Headless Cycles OPTIX plates (L4/T4 GPU only — never load on Lane A):**
  - `capybala-bpy` — concise headless `bpy` Cycles OPTIX hero-plate recipe (`<= 120` lines).
  - `blender-51-ref` — trimmed Blender 5.1 API quick-ref (full docs zipped in `_archive/blender-51-ref-docs.zip`).
- **Step 3 — Audio & SFX (all lanes, `EARSHOT_THREADS=2`):**
  - `real-sound` — licensed music/SFX sourcing, mixing, mastering.
  - `earshot` — base-only synthesized foley & UI SFX (sequential, no model downloads).
