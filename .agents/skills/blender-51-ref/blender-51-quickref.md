# Blender 5.1.2 Headless `bpy` API Quick Reference

Full upstream reference archive (15,089 files) is zipped at `_archive/blender-51-ref-docs.zip`.

## Key Breaking Changes (3.x / 4.x → 5.1)
- **Slotted Actions (4.4+/5.x):** `action.fcurves` is removed. Bind a slot and access F-curves via channelbag (`strip.channelbag(slot, ensure=True)` / `action_ensure_channelbag_for_slot` on 5.0+). Simple `obj.keyframe_insert(...)` still works directly.
- **Smooth Shading:** `mesh.use_auto_smooth` is removed. Use `bpy.ops.object.shade_smooth()` or a Smooth by Angle modifier.
- **Principled BSDF Sockets:**
  - `Specular` → `Specular IOR Level`
  - `Transmission` → `Transmission Weight`
  - `Clearcoat` → `Coat Weight` / `Coat Roughness`
  - `Emission` → `Emission Color` + `Emission Strength`
- **Compositor (5.x):** `scene.node_tree` is replaced by `scene.compositing_node_group` (a `CompositorNodeTree` with interface sockets and `Group Output`).
- **Grease Pencil v3 (5.x):** Use `bpy.data.grease_pencils`, `layers.new → frames.new(n).drawing → add_strokes(...)`.
- **Headless Cycles GPU Guard:** Always set `scene.cycles.denoiser = "OPTIX"` (GPU), `use_adaptive_sampling = True`, `max_bounces = 4`. Never run EEVEE headless on Colab.
- **CLI Invocation:**
  ```bash
  blender -b --python-exit-code 1 --python render_blender.py -- --out-dir /path/plates --fps 24
  ```
- **Context Safety:** Prefer data API (`bpy.data.*`, `object.constraints.new`, direct `.location`/`.rotation_euler`) over `bpy.ops` loops inside `--background` mode.
