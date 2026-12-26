# Hybrid-Cloud Video Automation Pipeline (`v1.0.0`)

Deterministic, AI-orchestrated motion graphics and 3D rendering offloaded from an 8 GB RAM, zero-dGPU Windows laptop to Google Colab CPU/GPU.

## Demo Showcase

<!-- Drag-and-drop planova-launch-v3.2-master.mp4 here in GitHub web editor for inline player -->

**Flagship Deliverable — `planova-launch` v3.2**

- **Video:** `1920x1080`, `60 fps`, `30.71s`, `h264` (`yuv420p`, `crf 20`)
- **Audio:** AAC `256k` @ `48 kHz`, EBU R128 `-14.0 LUFS`, `-3.1 dBTP` (`<= -1.0 dBTP`)
- **Verification:** Scannable vector QR decoded directly from final MP4 (`https://q.me-qr.com/hz7qxe2o`)

## 2-Lane Architecture

```mermaid
flowchart LR
    A["Beat Plan (beat-plan-v3.md)"] --> B["Stage 1: B&W Wireframes (STORYBOARD/wireframes)"]
    B --> C["Stage 2: Rendered Lookcheck (STORYBOARD/lookcheck)"]
    C --> D["Static QA (hyperframes lint + audit-motion.py)"]
    D --> E["Lane A: HyperFrames/GSAP (Colab CPU, crf 20)"]
    D --> F["Lane C: Blender 5.1.2 Cycles OPTIX (Colab L4/T4, 503 fallback)"]
    F --> G["FFmpeg Frame-Exact Slicing (plate1-orb, plate2-morph)"]
    G --> E
    E --> H["EBU R128 Master & Mux (mux_video.py)"]
    H --> I["QR Decode QA & Colab Teardown (colab ls = empty)"]
```

## Verified Engineering Benchmarks

| Metric | Value | Notes |
|---|---|---|
| Local workstation | 8 GB RAM, zero dGPU | Authoring, SFX generation, mastering, muxing, and audits only |
| Lane C 3D plates | `114` frames in `201s` (`1.76s/frame`) | `1920x1080`, `24 fps`, Blender 5.1.2 Cycles `OPTIX`, 64 adaptive samples, Tesla T4 via L4 `503` auto-fallback |
| Lane A full master | `1843` frames in `9m 38s` (`578s`) | `1920x1080`, `60 fps`, `crf 20`, Colab CPU |
| Audio QA | `-14.0 LUFS`, `-3.1 dBTP` post-AAC mux | `0` whoosh cues, `24` sparse tactile cues, mastered with `--ceiling 0.65` |
| Agent governance | `AGENTS.md` (`17` lines) + `motion-craft.md` (`12` lines) | Glob-scoped (`projects/**`) craft rules; `0` stray Colab VMs verified via `colab ls` |

## Repository Structure & Guardrails

```text
.
├── AGENTS.md                        # 17-line workspace entry contract & pointers
├── .agents/
│   ├── rules/                       # Glob-scoped rules (motion-craft, audio-ram-guard, concise-output)
│   └── skills/                      # Recipe layers (blueprint-kinetic-flow, hyperframes, real-sound, capybala-bpy)
├── tools/
│   ├── audit-motion.py              # Static source & final MP4 QA (LUFS, dBTP, codec, purity checks)
│   ├── capture-storyboard.py        # 2-stage wireframe & rendered lookcheck capture
│   ├── colab-render.ps1             # Headless Colab CPU/GPU runner, Drive delivery & VM teardown
│   ├── mux_video.py                 # FFmpeg video/audio mux wrapper
│   └── watch-ci.ps1                 # GitHub Actions fallback monitor
├── workflow/                        # Versioned pipeline specs & Colab runbook
├── experiences/                     # Verified post-mortem lessons (cloud, layout, audio, QR, v3.2 wrap)
└── projects/
    └── planova-launch/              # Beat plan, 9 HyperFrames compositions, versioned audio mixers, QR matrix
```

- **2-Stage Storyboard Gate:** B&W wireframes catch pacing and copy issues before coding; local Lookcheck stills catch framing and overlap defects before spending Colab compute.
- **Zero-Regression Static Checks:** `hyperframes lint --json` and `audit-motion.py --source` must pass with zero failures before launching cloud renders.
- **Token-Budgeted Governance:** Global rules stay minimal; motion/camera/audio constraints load automatically only when editing `projects/**`.
- **Single-Session Compute Safety:** Multi-plate Blender jobs batch into one VM, L4 `503` capacity errors auto-fall back to T4, and teardown verifies `colab ls` reports no active sessions.

## License & Third-Party Assets

Source code, pipeline tooling, rules, and documentation are released for portfolio inspection. Third-party audio tracks, brand/product reference captures, local caches, and rendered binary outputs (`*.mp4`, `*.wav`, `*.mp3`, `*.png`) are excluded via `.gitignore` and are not redistributed in this repository.
