---
name: capybala-bpy
description: "Headless Blender 5.1.2 Python (bpy) recipe for Cycles OPTIX GPU hero plates rendered on Colab L4/T4 and composited in HyperFrames."
---

# capybala-bpy — Headless Blender 5.1 Cycles OPTIX Hero Plates

Distilled English skill for Lane C (Blender 5.1.2 headless on Colab L4/T4 GPU; **never** install Blender locally on the 8 GB Windows workstation).

## Hard Execution Rules
- **Engine:** Always `scene.render.engine = 'CYCLES'`. **Never** use EEVEE headless.
- **Backend:** Prefer `OPTIX` with `CUDA` fallback; enable GPU device(s) in `bpy.context.preferences.addons['cycles'].preferences`; set `scene.cycles.device = 'GPU'`.
- **Denoiser & Speed:** Always set (Colab GPU containers lack `/usr/share/nvidia/nvoptix.bin` for `OPTIX` denoising, and CPU `OPENIMAGEDENOISE` is slow on 2-vCPU Colab):
  ```python
  scene.cycles.use_denoising = False
  scene.cycles.samples = 64
  scene.cycles.use_adaptive_sampling = True
  scene.cycles.max_bounces = 4
  ```
- **Color Management:** Use `AgX` (`scene.view_settings.view_transform = "AgX"`) when available.
- **Determinism:** No random seeds or wall-clock calls; keyframe all motion cleanly across `frame_start..frame_end`.
- **CLI Contract:** Accept `--out-dir` and `--fps` after `--` (invoked by `tools/colab-render.ps1 -Renderer blender`).

## Standard Headless Bootstrap
```python
import bpy, math, sys
from pathlib import Path
from mathutils import Vector

def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    # Parse --out-dir and --fps via argparse

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
prefs = bpy.context.preferences.addons["cycles"].preferences
for backend in ("OPTIX", "CUDA"):
    prefs.compute_device_type = backend
    prefs.get_devices()
    gpus = [d for d in prefs.devices if d.type == backend]
    if gpus:
        for d in prefs.devices:
            d.use = (d.type == backend)
        print(f"BLENDER_CYCLES_BACKEND={backend} DEVICES={[d.name for d in gpus]}", flush=True)
        break
scene.cycles.device = "GPU"
scene.cycles.use_adaptive_sampling = True
scene.cycles.use_denoising = False
scene.cycles.samples = 64
scene.cycles.max_bounces = 4
```

## Procedural Modeling & Material Rules
- **Smooth Shading:** Call `bpy.ops.object.shade_smooth()` (do **not** use removed `mesh.use_auto_smooth`).
- **Parenting Without Jump:**
  ```python
  child.parent = parent
  child.matrix_parent_inverse = parent.matrix_world.inverted()
  ```
- **Principled BSDF Sockets (Blender 4.0+/5.1):** Use `Base Color`, `Metallic`, `Roughness`, `Emission Color`, `Emission Strength`, `Coat Weight`, `Transmission Weight`, `Specular IOR Level`.
- **3-Point Studio Lighting:** Create `AREA` lights (`KeyLight` warm/cool hero, `FillLight` soft cool, `RimLight` strong edge separation) aimed with `Vector(target - loc).to_track_quat("-Z", "Y").to_euler()`.
- **Scale & Grounding:** Build in meters; place floor at `Z = 0` with low roughness (`0.12–0.22`) for crisp cobalt/hero reflections.

## Preview vs Final Plate Settings
- **Step 1.5b Lookcheck Still:** `960x540`, `16` samples, PNG into `projects/<slug>/STORYBOARD/lookcheck/`.
- **Hero Plate Master:** `1920x1080` (or plate crop), `24` or `30` fps, `64` adaptive GPU samples with `use_denoising = False` (`OPTIX` compute backend, `use_adaptive_sampling = True`), RGBA PNG sequence (`plates.tar.gz`) or H.264 MP4 (`yuv420p`) for compositing in HyperFrames.

## Geometry & Render QA Checklist
- Print active Cycles backend and GPU device name(s) to stdout.
- Ensure camera lens (`35–85mm`) frames the full hero silhouette with safe margin for HyperFrames UI overlay.
- Verify output frame count matches `frame_end - frame_start + 1`.
- For Blender 5.1 API breaking changes, load `.agents/skills/blender-51-ref/blender-51-quickref.md`.
