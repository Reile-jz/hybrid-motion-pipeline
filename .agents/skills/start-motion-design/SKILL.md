---
name: start-motion-design
description: Mandatory initializer for ANY motion-design piece, launch video, explainer, kinetic typography, video edit or SFX session inside "C:\Users\Alfred\Motion Design". Locks exactly ONE isolated mode, lazily loads only the skills/MCPs that mode needs, runs a preflight readiness check and a Step 0 Read-Receipt Gate BEFORE any scene/script/audio code is written. Use when starting a new build in this workspace. Do NOT use mid-session for rendering, audio generation or audits — those follow the locked mode.
---

# start-motion-design

Session initializer and gated router for the Motion Design workspace. Invoke BEFORE writing
any scene, script, audio cue or edit. You are a session starter, not a renderer.

## 1. Trigger & Rule Isolation

- Invoke at session start, before any composition, edit-map or SFX work.
- Lock **exactly ONE mode** from the table in §2. If the brief mixes modes (e.g. a launch reel
  plus a VOD cut), split into separate projects (`projects/<slug-a>/`, `projects/<slug-b>/`) and
  run this gate once per mode.
- NEVER load unused style skills. NEVER mix Skia/Cinetic code and HyperFrames SVG rigs in the
  same shot — composite pre-rendered plates only (PNG/WebM) if two engines must appear together.
- Never edit `contracts/` mid-build. `self-improve/` is append-only during normal builds.

## 2. Use-Case Mode Router (Step-Gated Lazy-Loading Table)

Lock ONE mode here, then load **only the active step's skills** per `workflow/workflow-3.md` (Step 1 at init; Step 2 engine/style skills at build; Step 3 audio skills at audio). Never preload Step 2/3 skills during Step 1.

| Mode | Local skills (loaded by active step in `workflow-3.md`) | Global skills | MCPs |
|---|---|---|---|
| `blueprint-launch` | Step 1: `cinetic-studio`; Step 2: `hyperframes`, `blueprint-kinetic-flow` (+ `hyperframes-cli`, `hyperframes-registry`, `media-use` on demand); Step 3: `earshot`, `real-sound` | — | — |
| `general-motion` | Step 1: `cinetic-studio`; Step 2: `hyperframes` (+ `hyperframes-cli`, `hyperframes-registry`, `media-use` on demand); Step 3: `earshot`, `real-sound` | — | — |
| `svg-story` | Step 3: `earshot` | `start-hyperframes` (delegate to ITS Step 0 gate immediately) | — |
| `flat-micro` | Step 3: `earshot` | `flat-motion` (or `sound-effects`) | — |
| `remotion-react` | Step 3: `earshot`, `real-sound` | `remotion-best-practices`, `remotion-markup` | — |
| `map-flyover` | Step 3: `earshot`, `real-sound` | `remotion-best-practices`, `remotion-maps` | — |
| `clip-edit` | Step 3: `real-sound` or `earshot` | — | `concat` (+ `autoclip` only if pulling from a long source) |
| `sfx-only` | Step 3: `earshot`, `real-sound` | — | — |

Local skills live in `.agents/skills/` — the only skills available in this workspace.
- **Primary render contract & catalog**: HyperFrames (`/hyperframes` + `/hyperframes-registry`) is the primary HTML/CSS/GSAP render contract and component catalog.
- **`cinetic-studio` scope**: direction, camera movement, lettering, and `tempo.py` pacing ONLY (never Remotion templates).
Optional add-on plates and recall MCPs:

- MCP `blender`: ONLY when the brief explicitly demands a single isolated hero 3D element,
  exported as a PNG/WebM plate into `projects/<slug>/input/`. Never a full 3D scene.
- MCPs `obsidian` / `graphify-main` / `memory`: ONLY if recalling past decisions or brand notes
  helps this brief. Skip otherwise.

## 3. Preflight Readiness Check (Lightweight, Zero Installs)

Run only the checks the locked mode needs. All paths double-quoted (space in path). NO package
installs — a missing tool is a STOP, not a pip call.

1. Project folder: `projects/<slug>/` exists, else create `projects/<slug>/{input,audio,out}/`.
   Raw assets must be COPIED into `projects/<slug>/input/` — never `..\..\input\` links.
2. Runtime: `Test-Path "C:\Users\Alfred\Motion Design\.venv\Scripts\python.exe"` and
   `ffmpeg`/`ffprobe` resolvable. Always call the venv Python directly; never `Activate.ps1`.
3. Mode-specific:
   - Any `earshot` mode: `$env:EARSHOT_THREADS="2"`, then `python -m earshot doctor` must report
     base OK with `problems: []`. NEVER trigger model downloads; NEVER call `earshot measure`
     (the `[listen]`/`measure` extra is NOT installed — base only). Listening/critique goes
     through `real-sound` QA or the human ear gate.
   - Any `cinetic-studio` mode: confirm `.agents\skills\cinetic-studio\scripts\fx_preview.py`
     and `tempo.py` exist.
   - Any `blueprint-kinetic-flow` mode: read `contracts\design-tokens.md`. If still
     `UNSTABLE — DO NOT FREEZE YET`, flag it in the receipt; sample/verify a luminous
     dark-polarity cobalt (classic `#0047AB` fails contrast on `#060608`) before locking palette.
   - Any MCP mode (`concat`/`autoclip`/`blender`): ping/list the MCP tool once before planning
     around it. Offline → STOP and report honestly.
   - Any global-skill mode: this workspace ships only `.agents/skills/`. If a mode names a
     global skill that is not present there, STOP and report
     (do NOT silently substitute another skill).
4. Media length note: `tools\audit-motion.py` ebur128 needs `>= 0.4 s` of audio. Run it on
   mastered final mixes, not raw one-shot SFX stems (< 0.4 s reads the `-70.0` sentinel).

## 4. Step 0 Mandatory Read-Receipt Gate (Output Before Writing Any Code)

Print this receipt block and get approval (or an explicit "autonomous" in the brief) before
Phase 2. If critical brief info is missing (aspect ratio, duration, target message/script,
missing input clip), ASK — do not guess.

```
LOCKED MODE: <mode>
ASPECT / FPS / DURATION: <e.g. 9:16 / 30 / 20s>
PROJECT SLUG: <slug>
LOADED SKILLS: <exact paths read this session>
SKIPPED SKILLS / MCPS: <everything in the router table not loaded>
TOOL READINESS: <pass/fail per preflight item> | earshot: BASE ONLY (no [listen]/measure)
CONTRACT STATUS: design-tokens.md = FROZEN | UNFROZEN (flag if unfrozen); audio-transient-spec.md = read
TOP 3 PITFALLS: <from self-improve\DISTILL_QUEUE.md + SCORECARD.md, with prevention steps>
                or "NONE YET — Build #1"
COMPONENT / PLATE PLAN:
  | element | source/engine | new or reused | reason |
PRE-BUILD BEAT & AUDIO-CUE TABLE:
  | timestamp | visual beat | anchor baton / transition | SFX role or --apex | music cue |
```

## 5. Four-Phase Gated Execution

Keep context tight (this skill + locked-mode skills only). Run as one Antigravity session:
`/plan` before each multi-file phase, get approval, then edit files directly. `/compact`
between phases if context grows.

- **Phase 1 — Init & Receipt:** Steps 1–4 above. Zero composition code. Wait for approval
  (proceed only if the brief explicitly says "autonomous").
- **Phase 2 — Script Lock:** Write the edit map into `projects/<slug>/`. No SFX, music bed or
  rendering yet — SFX generation (`earshot`, `EARSHOT_THREADS=2`) and the music bed (`real-sound`)
  happen in `workflow/workflow-3.md` Step 3.
- **Phase 3 — Build, Preview & Automated Gates:** Author the composition inside
  `projects/<slug>/`. Render a rough cut, then run the build gates: `fx_preview.py` (new FX),
  `tempo.py --tail 1` (pace dead spots), and `tools\audit-motion.py --source <file>` (HTML/SVG
  purity). Hard cap **2 fix rounds per stage** — after that, escalate with raw logs and STOP.
  Run the mastered-mix `tools\audit-motion.py` (`>= 0.4 s`) only after `workflow/workflow-3.md`
  Step 3.
- **Phase 4 — Master, Human Gate & Queue Log:** Master via
  `.agents\skills\real-sound\scripts\master.py` to `-14.0 LUFS` / `<= -1.0 dBTP`. Open the
  final MP4 + loudness strip for the human eye/ear gate — never auto-approve or publish. Then
  APPEND-ONLY log misses to `self-improve\DISTILL_QUEUE.md` and score the build in
  `self-improve\SCORECARD.md`. Do NOT run self-improve promotion (manual trigger only).
