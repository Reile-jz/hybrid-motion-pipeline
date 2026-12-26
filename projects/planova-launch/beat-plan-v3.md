# Planova AI — v3 Beat Plan (`Tactile Kinetic Precision`)

- **Pipeline**: `workflow-3.md` — **HARD STOP at Step 1.5a (Wireframe Gate)**
- **House Style**: **Tactile Kinetic Precision** (`.agents/skills/blueprint-kinetic-flow/SKILL.md`)
- **Canvas / FPS**: `1920×1080` · `60 fps` · `slice_duration_s = 30.709 s` (`1843` frames) · `cut_downbeat_s = 30.629 s`
- **Measured Tempo**: `90.6 BPM` (`quarter = 0.662 s`, `eighth = 0.331 s`)
- **Render Lanes**:
  - **Lane A (Primary)**: HyperFrames 2D/CSS/SVG/GSAP (Colab CPU + `crf 20`) — kinetic type, drafting grids, topo-contour dark canvas, live UI reflow, clean resolve.
  - **Lane C (Hero Plates Only)**: Blender 5.1.2 headless Cycles OPTIX (Colab L4 GPU, composited into Lane A) — strictly limited to **2 short tactile hero plates** (`Plate #1`: `~1.96 s`, `Plate #2`: `~2.72 s`).

---

## 1. Locked Asset Inventory (W1 — Zero Re-Invention)

All existing locked assets in `projects/planova-launch/` are verified intact and preserved untouched (existing v2 scene files `beat-plan.md`, `index.html`, `compositions/*`, `out/*` are NOT deleted until wireframes are approved):

| Asset | Status | Key Verified Details |
|---|---|---|
| `audio/beats.json` | Locked | `v3` dynamic STFT extraction · `30.709 s` (`1843` frames @ 60 fps) · `90.6 BPM` · `cut_downbeat = 30.629 s` · `riff1_slam = 5.797 s` (`0.957`) · `riff2_slam = 11.040 s` (`0.893`) · `demo_start = 11.680 s` (`1.000`) · `scan_start = 15.477 s` (`1.000`) · `vocal_drop = 18.176 s` (`0.936`) · `payoff_start = 21.483 s` (`0.883`) · `endcard_burst = 25.925 s` (`0.905`) · **late `vocal_drop = 26.693 s` (`0.965`)** |
| `audio/music-slice.wav` | Locked | `8,844,300` bytes (48 kHz master music slice) |
| `audio/final-mix-master.wav` | Locked | `8,844,242` bytes (existing mastered mix) |
| `audio/sfx/*` | Locked | `badge_ping.wav`, `card_thump.wav`, `click_apply.wav`, `hud_tick.wav`, `impact_bloom.wav`, `logo_chime.wav`, `logo_hit.wav`, `logo_shine.wav` |
| `text-pages.json` | Locked | PDF-verified copy from `input/planova-deck.pdf` (pages 1–16) |
| `text-forms.json` | Locked | Secondary extracted copy (confirms p.13 `"WHERE YOUR PLANO BA? TURNS TO PLANADO NA"`, p.14 `"TEAM 401"`) |
| `palette.json` | Locked | v2 WCAG-verified palette tokens (`#F8FAFC`, `#FFFFFF`, `#20283A`, `#151F3A`, `#2A66DE`, `#12BA82`, `#F60202`, etc.) |
| `src/qr_matrix.py` + `refs/p06-qr-crop.png` | Locked | **Note**: `src/qr-svg.js` is not present; the decode-verified 29×29 QR matrix for `https://q.me-qr.com/hz7qxe2o` lives in `src/qr_matrix.py` and will be rendered pixel-crisp from that module grid in Step 2 |

---

## 2. Persistent Hero Anchor — The Focus Core (`●`)

- **Physical Definition**: One signature tactile cobalt/glass 3D sphere (**Lane C** Blender Cycles OPTIX in hero plates) that flattens seamlessly into a razor-sharp precision dot / cursor reticle (**Lane A** HyperFrames SVG/CSS) during UI beats.
- **Unbroken Continuity Trace (Acts 1 → 2 → 3)**:
  1. **Beat 01 (`0.000–3.856 s`)**: Born as the pulsing period `.` in `"HELP."` (bottom-right corner of typography).
  2. **Beat 02 (`3.856–7.120 s`)**: Detaches from `.` and pops straight at camera as the **3D Focus Core orb** (**Lane C Plate #1**).
  3. **Beat 03 (`7.120–11.680 s`)**: Flattens into the live **precision cursor reticle** clicking `[Auto-Smart Plotting]`, triggering schedule reflow.
  4. **Beat 04 (`11.680–15.477 s`)**: Expands into the center **core of the `25:00` Adaptive Pomodoro dial**, then snaps horizontally to flip `On-Device Focus Guard` ON.
  5. **Beat 05 (`15.477–18.176 s`)**: Rides along the track as the **tactile slider thumb** on the `Monthly Reflection Scale`.
  6. **Beat 06 (`18.176–24.133 s`)**: Jumps to the bottom-right CTA as the **precision cursor** clicking `[Approve All]` on Professor Side UI.
  7. **Beat 07 (`24.133–25.925 s`)**: Contracts into a **solitary, taut breathing dot** hovering beneath `?` in `"WHERE YOUR PLANO BA?"` during the quiet tension pause.
  8. **Beat 08 (`25.925–28.640 s`)**: Erupts on the late vocal drop into the **3D Focus Core morphing into the sculptural Planova `p` bowl emblem** (**Lane C Plate #2**, zero QR).
  9. **Beat 09 (`28.640–30.709 s`)**: Settles calmly as the **signature dot** beside `PLANOVA AI` in the left column of the clean 2-column QR resolve.

---

## 3. Lane C Hero Plates Budget (Strictly 2 Short Plates)

| Plate | Window (`beats.json`) | Duration | Frames (60 fps) | Visual Role |
|---|---|---|---|---|
| **Plate #1 — Focus Core Pop-Out** | `5.120 – 7.120 s` | `2.00 s` | `48` (@ 24 fps) | Tactile cobalt/glass orb detaches from opening `.` on `riff1_slam` (`5.797 s`, kick `0.957`) into right/lower-right zone (clear of `ADAPTIVE.`) |
| **Plate #2 — Core-to-`p` Morph** | `25.925 – 28.675 s` | `2.75 s` | `66` (@ 24 fps) | Climax landing on `endcard_burst` (`25.925 s`, kick `0.905`): orb morphs into sculptural Planova `p` mark, pulses at `26.693 s` (`+0.77 s` vocal drop), glides smoothly to left third |

- **Total Lane C runtime**: `4.75 s` (`114` frames @ 24 fps in one single Colab L4/T4 Cycles OPTIX job) — keeps compute fast and preserves razor-flat **Lane A** × glossy **Lane C** material contrast.

---

## 4. 9-Beat Structure (Locked Strictly to `audio/beats.json`)

| Beat # | Time Window (s) | Frames (60 fps) | Key `beats.json` Anchors | Act | Polarity | Lane | Focal Subject (Strictly 1) | Camera / Motion Verb | Micro-SFX Cue (`audio/sfx/`) |
|---|---|---|---|---|---|---|---|---|---|
| **01** | `0.000 – 3.856` | `0 – 231` | hi-hat ticks `0.512, 1.179, 1.861, 2.517, 3.195` | **Act 1** — Manifesto Slap Hook | `Light <-> Dark` (rapid alternating full-bleed hits) | `Lane A` | Full-bleed centered single-line polarity slaps (no split-screen, no hyphenation, no footnote): `"DEADLINES."` → `"CALENDARS"` → `"DON'T"` → `"HELP."` | `POLARITY SLAP` (0.4–0.65 s hits, zero parked intro) | `hud_tick.wav` ×5 + dry slap transient |
| **02** | `3.856 – 7.120` | `231 – 427` | ticks `3.856, 4.501, 5.157`; **`riff1_slam` `5.797` (kick `0.957`)**; wiper `6.453` | **Act 1 → 2** — Launch | `Dark` | `Lane C -> Lane A composite` (**Plate #1**: `5.120–7.120 s`, `48f @ 24fps`) | 3D Focus Core orb pops cleanly out of `.` into right/lower-right zone, clear of `ADAPTIVE.` letters | `3D POP-OUT + Z-PUNCH` | `impact_bloom.wav` (`5.797 s`) + wiper swoosh (`6.453 s`) |
| **03** | `7.120 – 11.680` | `427 – 701` | `action_start` `7.120`; kicks `8.421, 9.733`; **`riff2_slam` `11.040` (`0.893`)** | **Act 2** — Living UI Proof | `Light` (Drafting Grid + `+` crosshairs) | `Lane A` | **Schedule Calendar** (p.07): brisk prompt typing (`7.12–8.90 s`), `[Auto-Smart Plotting]` click at `9.20 s` + Z-pullback giving Tue/Thu `AUTO-PLOTTED` blocks `>1.7 s` real reading time | `MACRO ZOOM -> Z-PULLBACK` | `click_apply.wav` (`9.20 s`) + reflow whoosh + `riff2_slam` hit (`11.040 s`) |
| **04** | `11.680 – 15.477` | `701 – 929` | **`demo_start` `11.680` (`1.000`)**; kicks `12.357, 13.008, 13.669, 14.485` | **Act 2** — Living UI Proof | `Dark` (Topo-Contour) | `Lane A` | **Focus Studio** (p.08): clean asymmetric split — `+22% task completion` / `-40% concentration breaks` left (no redundant bottom-left Focus Guard box) + `25:00` Adaptive Pomodoro dial & `Focus Guard [ON]` toggle right | `DIAL EXPAND + TOGGLE SNAP` | `card_thump.wav` (`11.680 s`) + toggle snap (`13.669 s`) + ping (`14.485 s`) |
| **05** | `15.477 – 18.176` | `929 – 1091` | **`scan_start` `15.477` (`1.000`)**; fills `15.771, 15.920, 16.245, 16.880`; `17.541` (`0.738`) | **Act 2** — Living UI Proof | `Light` (Drafting Grid) | `Lane A` | **Wellness Check** (p.09): full-width horizontal `Monthly Reflection Scale` slider + single `100% Voluntary & Private` consent pill below | `SLIDER GLIDE + PAN` | slider glide (`15.77–16.88 s`) + `badge_ping.wav` (`17.541 s`) |
| **06** | `18.176 – 24.133` | `1091 – 1448` | **`vocal_drop` `18.176` (`0.936`)**; hits `18.848, 20.160 (0.928), 21.483 (0.883), 22.805` | **Act 2** — Living UI Proof | `Dark` (Topo-Contour) | `Lane A` | **Professor Side UI** (p.10): start macro-zoomed on `Pending -> Approve All`, click at `20.160 s`, then pull back as counter ticks `12 / 38 → 38 / 38 ADMITTED` while rows cascade approved | `MACRO CLICK -> PULLBACK COUNT-UP` | vocal-drop burst (`18.176 s`) + `click_apply.wav` (`20.160 s`) + chime (`21.483 s`) |
| **07** | `24.133 – 25.925` | `1448 – 1556` | chorus_hit `24.133`, `24.965`, quiet tension into `25.451` | **Act 3** — The Breath | `Light` (Stark Paper, ~90% negative space) | `Lane A` | Quiet `1.79 s` tension pause — single centered line `WHERE YOUR “PLANO BA?”` (quoted/emphasized `PLANO BA?`) + solitary taut dot under `?` | `BREATH HOLD + MICRO-PUSH` | quiet tension dip + single crisp tick (`25.451 s`) |
| **08** | `25.925 – 28.640` | `1556 – 1718` | **`endcard_burst` `25.925` (`0.905`)**; **LATE `vocal_drop` `26.693` (`0.965`)**; `28.000` (`0.866`) | **Act 3** — Tactile Payoff Climax | `Dark` | `Lane C -> Lane A composite` (**Plate #2**: `25.925–28.640 s`, `66f @ 24fps`) | Sequential payoff: 3D orb morphs into Planova `p` mark at `25.925 s` & glides to left third so `PLANOVA AI / TURNS TO PLANADO NA.` reveals cleanly on right at `26.693 s` (**ZERO QR**) | `3D MORPH -> LEFT GLIDE + REVEAL` | `logo_hit.wav` (`25.925 s`) + `logo_shine.wav` (`26.693 s`) |
| **09** | `28.640 – 30.709` | `1718 – 1843` | snare/drop `28.640` (`0.877`), `29.963`, **`cut_downbeat` `30.629` (`0.887`)** | **Act 3** — Clean Resolve & QR | `Light` (Crisp Paper) | `Lane A` | Balanced 2-column resolve (`2.0 s` scannable hold): Left `PLANOVA AI` + `TEAM 401` (p.14); Right pixel-crisp QR (`src/qr_matrix.py`) + `SCAN IT : )` (p.06) | `SLIDE-SPLIT + QR LOCK` | `logo_chime.wav` (`28.640 s`) + clean tail cut (`30.629 s`) |

---

## 5. Pacing Contrast Verification (v2 Fixes)

- **No parked 5-second intro**: Act 1 hits immediately on `0.512 s` with 5 rapid Light ↔ Dark polarity slaps across `0–3.856 s`.
- **Dynamic energy curve**: `Fast Burst (0–5.8s)` → `Smooth Macro↔Micro Glide (7.1–24.1s)` → `Quiet Breath (24.1–25.9s, 1.79s)` → `Tactile 3D Drop Climax (25.9–28.6s)` → `Clean QR Resolve (28.6–30.7s)`.
- **No static QR on the drop**: The track's biggest late drop (`25.925 s` kick `0.905` + `26.693 s` vocal drop `0.965`) lands purely on the Lane C 3D Focus Core → `p` logo morph (Beat 08). The scannable QR appears strictly in the calm Beat 09 resolve (`28.640–30.709 s`).
- **No nested `preserve-3d` clutter**: Every Act 2 beat has strictly **1 focal UI subject** on a spacious single plane using the master camera rig perspective only.
