# Colab Render & Google Drive Auto-Save (Motion Design)

When asked to render a Motion Design project on Google Colab:

1. **Confirm Step 1.5 gate first:** Human must explicitly approve `projects/<slug>/STORYBOARD/lookcheck/storyboard-sheet.png` before running a full video render.
2. **Choose compute & renderer** (wrapper defaults pure HTML/CSS/SVG HyperFrames to **CPU + `-Crf 20`** to cut ~40+ MB downloads down to ~12–15 MB; GPU jobs default to **L4** with T4 fallback):
   ```powershell
   # Lane A: Pure HTML/CSS/SVG HyperFrames (CPU, crf 20; use -Fps 30 for preview, -Fps 60 for master)
   & "C:\Users\Alfred\Motion Design\tools\colab-render.ps1" -Project <project> -Renderer auto -Compute cpu -Crf 20 -Fps 60 -AudioMode none

   # Lane B: Three.js WebGL inside HyperFrames (L4 GPU + mandatory NVIDIA non-SwiftShader preflight)
   & "C:\Users\Alfred\Motion Design\tools\colab-render.ps1" -Project <project> -Renderer hyperframes -Compute l4 -Crf 20 -Fps 60 -AudioMode none

   # Lane C: Blender 5.1 Headless Cycles OptiX plates (L4 GPU; never headless EEVEE)
   & "C:\Users\Alfred\Motion Design\tools\colab-render.ps1" -Project <project> -Renderer blender -Compute l4 -BlenderScript src/render_blender.py -BlenderOutput png_seq -Fps 60
   ```
   - Use `-Compute auto|cpu|l4|t4|a100` (`auto` selects `l4` for Blender or Three.js-detected projects, `cpu` otherwise).
   - Use `-AudioMode muxed` only when the audio file is bundled inside the project.
   - Add `-DryRun` to inspect bundle contents, detected lane, and compute target without renting a VM.
   - Never run `colab drivemount`.
3. **What the script guarantees automatically:**
   - Packs a minimal archive (excludes `STORYBOARD/`, `out/`, `refs/`, `artifacts/`, `.mp4/.mov`, and `audio/` when `-AudioMode none`).
   - On Three.js/WebGL GPU runs: executes a mandatory preflight verifying `WEBGL_debug_renderer_info` returns `NVIDIA` (fails fast if `SwiftShader` or `llvmpipe` is detected so CU/hr are never wasted).
   - On Blender headless runs: downloads/caches Linux Blender 5.1 tarball on Colab and invokes `blender -b --python <script>` with Cycles CUDA/OptiX enabled (never EEVEE headless), exporting PNG sequence (`plates.tar.gz`) or H.264/ProRes MP4 plates.
   - Stages downloads locally in `%TEMP%\motion-stage-<project>-<stamp>\`, verifies non-empty primary output, then copies to `G:\My Drive\Motion Design Renders\<project>\<YYYY-MM-DD_HHMMSS>\`.
   - Stops the Colab VM in `finally` (`STOPPED=<session>`) to prevent idle CU burn.
4. Report only `SAVED=`, video/plate metrics, `STOPPED=`, and any blocker.
