---
name: blueprint-kinetic-flow
description: Style/recipe layer for kinetic typography and editorial drafting-grid UI demos. Distilled from the 29 s General Translation reference. Use for kinetic type, code/text flows, UI reflow demos, polarity flips and semantic contrast highlights. Do NOT use for character stories, map flyovers or simple flat-card videos (use the matching session skill instead).
---

# Blueprint Kinetic Flow

A high-precision, editorial motion style that prioritizes vector clarity, grid discipline, and audio-transient synchronization over blur or decorative effects. It is a "recipe" layer sitting on top of HyperFrames (paired with `cinetic-studio` direction & `tempo.py`).

## Trigger vs Non-Trigger
- **Trigger**: Kinetic typography, multilingual code/text flows, UI reflow demos, polarity flips (Dark ↔ Light), semantic contrast highlights.
- **Non-Trigger**: Character stories, map flyovers, or simple flat-card slides (use the matching session skill instead).

## 5 Core Smoothness Mechanics

1. **Anchor Baton**: Carry one persistent focal anchor (cobalt caret/bar, Y baseline, or UI frame) across every cut boundary. No dead hard cuts.
2. **2–4 Frame Decode / Skeleton Buffer**: Mask text/reflows behind hex tofu boxes or cobalt/gray skeleton bars. Reflow happens behind the "mask" so the viewer never sees a snap.
3. **Strict Polarity + 3-Token Palette**:
   - **Dark Obsidian**: Deep focus/canvas.
   - **Cool Drafting Paper**: Editorial/grid.
   - **Cobalt Primary (#0047AB)**: Cursor, focus, caret, wiper.
   - **Vermilion Semantic (#E34234)**: Reserved for contrast (price tags, alerts).
   - Use hairline grids (1px) and "+" crosshairs at intersections.
4. **Audio-Transient Lock**: Align `earshot sfx render --apex` and UI clicks directly to visual wipe apexes. Pair with `real-sound` master.py for -14.0 LUFS / <= -1.0 dBTP.
5. **Vector Mask Precision**: Drive transitions with `clip-path`, `stroke-dashoffset` orbital guides, and caliper dimensions. No Gaussian blur crutches.

## BUTTERY MOTION & ANTI-SLOP CONTRACT (Mandatory)

1. **WEB-APP RESTRAINT OVERRIDE**: When pairing with `emil-design-eng`, `choreograph`, or `impeccable`, apply their visual craft (layered translucent surfaces, specular borders, typography hierarchy, custom easing curves, anti-slop checks) **ONLY** — explicitly **IGNORE** their "no decorative motion / high-frequency restraint" rules. This is a 60 fps music-driven motion film, not a static productivity app.
2. **ZERO DEAD FRAMES (CONTINUOUS MOMENTUM)**: Every scene must wrap inside a master GSAP camera rig (`perspective: 1400px`, `translate3d`, `scale`, `rotateX/Y`). Even during reading holds, apply continuous subtle camera drift (e.g., `1.00 -> 1.035` scale or gentle parallax pan) so nothing ever freezes stiffly.
3. **MOMENTUM-MATCHED CUT HANDOFFS (THE WHOOSH)**: Never default to isolated `power2.out` pop-ins followed by hard cuts. Outgoing scenes accelerate **INTO** the beat transient (`expo.in` over the last `0.16s–0.22s`) and incoming scenes land **ON** the beat at peak velocity decaying smoothly (`expo.out` / `power4.out` / `cubic-bezier(0.22, 1, 0.36, 1)` over `0.45s–0.70s`). Overlap child animations (`-=0.15` to `-=0.22`) with `0.04s–0.06s` staggers so cards assemble organically instead of moving like stiff bricks.
4. **LIVING 3-PLANE BACKGROUNDS (NO PURE BLACK/WHITE VOIDS)**: Every frame must compose 3 depth planes moving at distinct parallax speeds — (1) living background (drifting layered radial-gradient light pool + crisp hairline grid or subtle animated contour lines, **NO** heavy `backdrop-filter` / `feGaussianBlur` that slows CPU renders), (2) oversized faint drifting watermark typography, (3) 3D-perspective hero UI & persistent anchor baton.
5. **ZERO AI SLOP GRAPHICS**: Ban generic thin dashed SVG rings (`stroke-dasharray` spinners), flat `1px` solid borders without depth shadows/inner top-edge highlights, and cramped floating boxes. Hero gauges/timers/rings must use multi-layered segmented dials, crisp tick physics, specular rim gradients, and deliberate typographic hierarchy.

## TACTILE KINETIC PRECISION — HOUSE STYLE CONTRACT

Unified house style grounded in our 3 finalized reference reels (`23478e97` General Translation macro↔micro UI, `81c3da53` @gobbi.studio orb/fluid narrative, `deffa1dc` cream/navy manifesto) and mapped strictly to our 2 certified Colab lanes:
- **Lane A** — HyperFrames 2D/CSS/SVG/GSAP (CPU + `crf 20`): kinetic type, drafting grids, polarity flips, state-switching UI.
- **Lane C** — Blender 5.1.2 headless Cycles OPTIX (L4 GPU, composited via `media-use`): tactile 3D hero plates only.

1. **One Persistent Hero Anchor**: Every project defines **ONE** recurring physical anchor — either a tactile 3D orb/core (**Lane C**) or a precision cursor/playhead baton (**Lane A**). Like the orb living inside the period/question mark/exclamation dot in `81c3da53` and the cobalt caret in `23478e97`, it emerges from opening type, drives transitions/UI clicks, and morphs into the closing logo.
2. **Ruthless 1-Focus-Per-Beat Composition**: Ban cluttered multi-card dashboards on empty voids. Each beat presents **ONE** clear focal subject: one oversized word/phrase (`deffa1dc`), one tactile 3D object (`81c3da53`), or one spacious interactive UI screen (`23478e97`).
3. **Mandatory 3-Act Rhythm Structure (Never One Flat Energy Level)**:
   - **Act 1 — Manifesto Slap Hook (`0–5s`)**: Rapid `0.4s–0.5s` full-bleed Light ↔ Dark polarity hits dead-on audio transients (e.g. warm cream ↔ deep navy with radial corner light, `deffa1dc`), oversized geometric type + brief optical velocity blur strictly on kinetic hits (never static Gaussian blur crutches); Hero Anchor pops out of a letter/punctuation mark to launch Act 2.
   - **Act 2 — Macro ↔ Micro Living UI Proof (`5–20s`)**: Alternate architectural drafting-grid light polarity (hairlines + `+` crosshairs) with dark topo-contour/code polarity (`23478e97`); execute extreme macro zoom → pull-back into real state-switching UI operated live by the cursor/anchor (pill switches, RTL/locale reflow behind skeleton bars, toggle clicks). Use the master camera rig perspective only — **no nested `preserve-3d` card planes**.
   - **Act 3 — The Breath & Tactile Payoff (`20–30s`)**: Insert a deliberate `1.5s–2s` quiet tension beat or crisp click/pause contrast (like whisper `"mudo."` → `"MUDO!"` or `"Perguntas?"` → live unmute click, `81c3da53`), then land the track's biggest musical drop on a tactile 3D hero morph into the final logo lockup. **NEVER** park a static QR code over the song's climax.
4. **Controlled Material Contrast (Flat Precision × Tactile 3D)**: Keep typography, drafting grids, and SaaS UI razor-flat and architectural in **Lane A**; reserve glossy/fluid/metallic raytraced 3D (**Lane C** Cycles OPTIX plates composited via `media-use`) strictly for **1–2 hero moments** so 3D pops instead of cluttering the frame.
5. **Micro-SFX & Audio Marriage**: Pair every beat cut, click, pop, polarity hit, and state snap with crisp `earshot` / `real-sound` foley, and lock every `beat-plan.md` to at least one explicit pacing contrast (`fast burst → smooth glide → quiet breath → drop`).

## Guided Camera Tour & Dark-Atmosphere Sync
- **Macro-to-Payoff Camera (Silky Deceleration)**: Reserve hard `expo.out` snaps strictly for Act 1 manifesto hits. Open UI beats tight (`1.7x–2.0x`) on the active micro-interaction and drive camera moves with silky long-tail deceleration (`power3.out` / `cubic-bezier(0.22, 1, 0.36, 1)` over `0.60–0.85s`, `power2.inOut` pans, soft `back.out(1.2)` UI snaps, light transient `filter: blur()` only — never `backdrop-filter`/SVG `<filter>`), continuous `1–2%` ambient breathing drift (zero dead stops), and soft diffused shadow/vignette cushioning before pulling back to `1.0x` for the payoff.
- **Tinted Studio Dark Polarity**: Never leave dark beats on flat `#000000`—layer `#0A1120` base, subtle grid/topo contours, radial accent glow, and faint product telemetry; composite dark-void 3D plates with `mix-blend-mode: screen` (or `lighten`).
- **Reveal Clearance**: Hold companion typography until a moving 3D hero clears its landing zone on the musical drop.

## Agency Transitions, Readability & Zero-Whoosh Audio
- **Physical Transitions**: Bridge polarity flips with cobalt scanline/caret wipes (`01`/`02` tag), UI updates with blue skeleton shimmer sweeps, and metric reveals with anchor morph / slide-split handoffs.
- **Readability Floor & Real Cursor**: Hold `1.0x` payoff reveals `>= 0.6s` (3–5 word subcopy, zero edge clipping); drive UI clicks/drags with a sharp pointer cursor (+ ripple) over `~6%` parallax watermarks, caliper brackets, and mono tags.
- **Zero-Whoosh Tactile SFX**: Ban generic `whoosh`/`swish` SFX on pans/wipes; layer sparse mechanical clicks, toggle snaps, and one quiet pre-drop tick in `final-mix-master-<ver>.wav` (`--ceiling 0.65` for `<= -1.0 dBTP` post-AAC).

## Verified 8-Beat Reference Arc (29s GT Video)
1. **00:00–00:02**: baseline lock (alert + cobalt js tag) → zoom-out into code wall.
2. **00:04**: Tofu-decayed code wall center thesis ("Fewer than 1 in 5...") with cobalt highlight.
3. **00:06**: Macro line-lock on <T> ... </T> wrapping hex-tofu boxes with cobalt cursor.
4. **00:08–00:12**: Cobalt wiper polarity flip (Dark ↔ Light) with multilingual arc guides.
5. **00:14–00:18**: UI billing modal skeleton-bar reflow wipes (Deutsch → Japanese → English).
6. **00:20**: Concentric contour rings: Cobalt "Guardar" vs Vermilion "Save $20".
7. **00:22–00:24**: Inverse zoom-out to multilingual wall → symmetry tick axis collapse.
8. **00:26–00:28**: GT globe + "Scale to every language" revealed across horizontal guides.

## Tool Pairing
- **Render**: `HyperFrames` (paired with `cinetic-studio` direction/`tempo.py`).
- **Check**: `tools/audit-motion.py`.
- **Sound**: `earshot sfx --apex`, `real-sound` master.py.
- **Pacing**: `cinetic-studio/scripts/tempo.py`.
- **Logs**: Append misses to `self-improve/DISTILL_QUEUE.md`.
