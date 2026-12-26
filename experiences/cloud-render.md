# Cloud Render & Drive

## PowerShell UTF-8 BOM in Colab Exec
- **Context:** `colab exec -f <script.py>` crashed with `SyntaxError: invalid non-printable character U+FEFF`.
- **Fix:** Write remote scripts with `[System.IO.File]::WriteAllText($RemotePy, $RemoteCode, [System.Text.UTF8Encoding]::new($false))`.
- **Rule:** Never use PowerShell 5.1 `Set-Content -Encoding UTF8` for Python files sent to Colab/IPython.

## Linux Headless Chromium Shared Libs (HyperFrames)
- **Context:** `chrome-headless-shell` failed in Colab root container (`Target closed`).
- **Fix:** Install `libnspr4 libnss3 libatk1.0-0 libatk-bridge2.0-0 libcups2 libdrm2 libxkbcommon0 libxcomposite1 libxdamage1 libxfixes3 libxrandr2 libgbm1 libpango-1.0-0 libcairo2` plus `libasound2t64 || libasound2`.
- **Rule:** Keep these libs in `colab-render.ps1` `install_base_deps` for `hyperframes` mode.

## `tempo.py` Missing Sibling `study.py`
- **Context:** Colab render succeeded (`5m12s`) then aborted when `tempo.py` raised `ModuleNotFoundError: study`.
- **Fix:** Include `.agents/skills/cinetic-studio/scripts/study.py` in the tar bundle and wrap `tempo.py` in `try/except` writing warnings to `tempo.txt`.
- **Rule:** Never let a non-fatal pace check fail a completed cloud render download.

## Skia Linux Dependencies (Colab / GH Actions)
- **Context:** `ubuntu-latest` failed in 29 s with `ImportError: libEGL.so.1`.
- **Fix:** Install `ffmpeg libegl1 libgl1 libfontconfig1 fonts-liberation fonts-dejavu-core` with `DEBIAN_FRONTEND=noninteractive`.
- **Rule:** Keep GL/font libs in both `colab-render.ps1` (skia branch) and `render-motion.yml`.

## `.gitignore` Hiding Project PNG Assets
- **Context:** Global `*.png` rule silently skipped `projects/planova-flagship/assets/*.png` on `git add`.
- **Fix:** Add narrow negation `!projects/<slug>/assets/*.png` in `.gitignore` while keeping `*.wav`, `*.mp3`, `*.mp4`, `refs/`, and `out/` ignored.
- **Rule:** Always check `git diff --cached --name-only` before pushing a project to cloud renderers.

## `.gitignore` Blocking `projects/*/audio/` Hides `beats.json`
- **Context:** Ignoring the entire `projects/*/audio/` directory hides `audio/beats.json` from Antigravity indexing/tools.
- **Fix:** Ignore media extensions (`*.wav`, `*.mp3`, `*.flac`, `*.m4a`, etc.) instead of the whole `audio/` folder.
- **Rule:** Keep small metadata files like `audio/beats.json` and `audio/CREDITS.md` visible; ignore only binary media.

## Headless Chrome SwiftShader Fallback on Colab GPU
- **Context:** A HyperFrames T4 run took 31m 29s and downloaded 43.2 MB because headless Chrome fell back to CPU SwiftShader on 2 vCPUs while burning GPU CU/hr.
- **Fix:** Route pure HTML/CSS/SVG HyperFrames to CPU + `crf 20` (~12–15 MB); on Three.js/WebGL GPU runs, require a preflight confirming `WEBGL_debug_renderer_info` returns `NVIDIA` (fail fast on SwiftShader/llvmpipe).
- **Rule:** Never rent a GPU without a verified NVIDIA preflight; keep pure 2D HyperFrames on CPU + `crf 20`.

## Transient `google-colab-cli` Disconnects (`RemoteDisconnected` / `10054`)
- **Context:** During live smoke tests, `colab stop` and `colab new` hit transient `RemoteDisconnected` and `colab download` hit `ConnectionResetError(10054)` after a finished render (`md-_smoke-test` stayed alive once after `finally`).
- **Fix:** Added a 2-attempt retry guard on `colab stop` (printing `STOP_WARN=` on failure instead of false `STOPPED=`) and a 3-attempt backoff retry on `colab download` inside `tools/colab-render.ps1`.
- **Rule:** Always retry `colab stop` and `colab download`, and verify with `colab ls` whenever a CLI call throws a connection reset.

## Colab L4 HTTP 503 Capacity Fallback to T4 (Blender 5.1.2 OptiX)
- **Context:** `colab new --gpu L4` returned HTTP 503 (capacity temporarily unavailable) during smoke testing.
- **Fix:** Fell back to `-Compute t4`; Blender 5.1.2 (`377 MB`) downloaded in `1s` (`34s` with extract) and rendered Cycles `OPTIX` on `Tesla T4` (`12` frames @ `960x540`, `32` samples + OIDN in `153s`).
- **Rule:** When L4 returns HTTP 503, fall back cleanly to `-Compute t4` rather than looping on L4; never fall back to CPU for Cycles.

## Blender Cycles GPU Denoiser Rule on Colab (OPTIX Compute + Denoising OFF)
- **Context:** Colab GPU containers lack `/usr/share/nvidia/nvoptix.bin` (breaking `scene.cycles.denoiser = 'OPTIX'`), and `OPENIMAGEDENOISE` runs on Colab's 2 vCPUs with heavy per-frame overhead.
- **Fix:** Keep Cycles compute backend on `OPTIX` (with `CUDA` fallback), set `scene.cycles.use_denoising = False`, `scene.cycles.samples = 64`, `scene.cycles.use_adaptive_sampling = True`, and `scene.cycles.max_bounces = 4`.
- **Rule:** Never enable `OPTIX` denoising or `OPENIMAGEDENOISE` on Colab; `colab-render.ps1` warns if either is detected.

## Colab Headless Chromium Locks Three.js WebGL to Software (SwiftShader / llvmpipe)
- **Context:** On Colab Tesla T4 with `chrome-headless-shell` 158, both Vulkan (`ANGLE (Google, Vulkan 1.3.0 (SwiftShader Device (Subzero) (0x0000C0DE)), SwiftShader driver)`) and EGL (`ANGLE (Mesa, llvmpipe (LLVM 20.1.2 256 bits), OpenGL ES 3.2)`) fell back to CPU software rasterization.
- **Fix:** Keep the mandatory NVIDIA `WEBGL_debug_renderer_info` preflight fail-fast (aborted in `94s`, saving CU/hr); defer Lane B on Colab and run **2 production lanes**: Lane A (HyperFrames CPU + `crf 20`) + Lane C (Blender 5.1.2 Cycles `OPTIX` GPU).
- **Rule:** Never run Three.js WebGL on Colab headless Chromium; use Lane C (Blender Cycles `OPTIX`) for all 3D hero plates until Colab exposes NVIDIA Vulkan/EGL ICDs.
