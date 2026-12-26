# AGENTS.md — Motion Design workspace

- **Space-in-path Rule**: Always double-quote `"C:\Users\Alfred\Motion Design"` in every command.
- **Python**: Use `"C:\Users\Alfred\Motion Design\.venv\Scripts\python.exe"` directly; never bare `python` or `py`.
- **RAM guard**: `EARSHOT_THREADS=2` (8 GB RAM machine; never raise it; no model downloads).
- **contracts/ lock**: read-only; edits only via `self-improve/` promotion gate with explicit user approval.
- **self-improve/ append-only & DORMANT**: invoke only with "run self-improve".
- **Execution model**: Antigravity native — `/plan` before multi-file builds, then direct file edits after approval; `/compact` between phases. One active session writes to a project at a time; never invoke legacy worker scripts.
- **Cloud render (Colab CLI primary, Notebook & GitHub Actions fallback)**: Local 8 GB workstation handles authoring, SFX generation, mastering, muxing, and audits only. Render full frame sequences and MP4s via `"C:\Users\Alfred\Motion Design\tools\colab-render.ps1"` (CPU runtime; quiet logs; auto-downloads to `G:\My Drive\Motion Design Renders\<project>\<timestamp>\`; auto-stops VM — see `workflow/colab-render.md`). Fallbacks: `colab/render_motion.ipynb` or GitHub Actions `.github/workflows/render-motion.yml` (`tools/watch-ci.ps1`).
- **Check Rule**: Every render or tool run must pass `tools/audit-motion.py`.
- **MUST-READ (Video/Storyboard/Edit)**: Read `workflow/workflow-3.md` (pipeline gates) before any video, storyboard, or editing task; read `.agents/skills/blueprint-kinetic-flow/SKILL.md` (house style) from workflow-3 Step 2 onward, not at Step 1. Exception: small-edit path below.
- **Small-edit path (exception to MUST-READ)**: Single-file copy/color/timing tweaks may skip full `SKILL.md`/`workflow-3.md` preload, but MUST still run `hyperframes lint` + `audit-motion.py --source`, plus PDF copy verification + still check (copy/color) or beat-anchor check (timing).
- **Concise output**: report only changed paths, gate/command results, and blockers.
- **Pointers** (read on demand — do not preload):
  - Workspace catalog & skill routing → `INDEX.md`
  - Active pipeline (follow latest version; load only the active step's skill) → `workflow/README.md`
  - Conditional pitfall log (read only when stuck/confirming) → `experiences/README.md`
  - Session initializer → `.agents/skills/start-motion-design/SKILL.md`; scoped rules → `.agents/rules/` (flat, one level deep).
