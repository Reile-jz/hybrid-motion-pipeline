# HyperFrames Layout & GSAP

## `plugin-cli.mjs` Semver Resolution Hang
- **Context:** `node plugin-cli.mjs` hung resolving `hyperframes@>=0.10.33` via npm on Windows.
- **Fix:** Run the cached binary directly (`%LOCALAPPDATA%\npm-cache\_npx\<hash>\node_modules\hyperframes\bin\hyperframes.mjs`) for local `lint`/`doctor`.
- **Rule:** Keep cloud runners using `npx --yes hyperframes`; locally check cached `_npx` first before retrying `npx`.

## Zero External CDN Fetches
- **Context:** HyperFrames contract forbids external network fetches during preview/render.
- **Fix:** Copy `gsap.min.js` from HyperFrames vendor dir into `projects/<slug>/assets/gsap.min.js` and load locally.
- **Rule:** Vendor runtime scripts, logos, and QR SVGs inside `assets/` for every project.

## Deterministic Text State Changes (No `tl.call` Mutations)
- **Context:** `tl.call(() => el.textContent = ...)` breaks on reverse seek/scrub.
- **Fix:** Stack before/after `<span>` elements and crossfade opacity with `tl.fromTo`.
- **Rule:** Every visible state must be a pure function of timeline time.

## `data-var-text` Strips Nested `<span>` Styling
- **Context:** Putting `data-var-text="brandName"` on a two-tone wordmark overwrites the inner accent `<span>`.
- **Fix:** Use `data-var-text` only on plain-text nodes (e.g., taglines); omit it on stylized wordmarks.
- **Rule:** Verify variable bindings against HTML structure before rendering.

## `text_occluded` on Tight Card Stacks & Repeated `fromTo`
- **Context:** `hf_check` flagged 5 `text_occluded` errors in `01-hook.html` when cards overlapped vertically; `lint` flagged repeated `fromTo` and overlapping tweens.
- **Fix:** Give stacked cards clean vertical gaps (`>= 20px`) with subtle `x`/rotation squeeze (`y: ±6px`); add `immediateRender: false` to later `fromTo` calls and separate tween start times.
- **Rule:** Aim for `hyperframes lint --json` = `0 errors, 0 warnings` before spending cloud render time.

## Global Skill Leak from `npx hyperframes skills update`
- **Context:** Running `npx hyperframes skills update` installs/leaks HyperFrames skills globally instead of project-locally.
- **Fix:** Install project-locally with `npx skills add heygen-com/hyperframes --skill <name> --agent antigravity --yes` (add `--copy` if Windows symlinks fail).
- **Rule:** Never run `npx hyperframes skills update` or `-g` in this workspace; keep all skills under `.agents/skills/`.

## SVG `<g>` Rotation Pivot Drift in GSAP
- **Context:** Rotating `<g>` elements inside `<svg viewBox="-340 -340 680 680">` via GSAP without `svgOrigin` caused concentric Arc-Reactor rings to orbit off-center across every scene.
- **Fix:** Place each rotating SVG ring inside its own `position: absolute; inset: 0; transform-origin: 50% 50%` HTML `<div>` and rotate the wrapper `<div>`.
- **Rule:** Rotate HTML layer wrappers around `50% 50%` rather than nested SVG `<g>` tags for guaranteed concentric spins.

## `data-layout-allow-occlusion` & Purity Comment False Positives
- **Context:** `hf_check` flagged `text_occluded` on background watermarks behind UI cards despite `data-layout-allow-overlap`; `audit-motion.py --source` matched the literal word `feGaussianBlur` inside an HTML comment.
- **Fix:** Add `data-layout-allow-occlusion` to intentional background watermarks/reticle-framed labels, and never mention forbidden token names inside HTML comments.
- **Rule:** Run `tools/audit-motion.py --source` locally before spending a Colab render pass.

## Nested `preserve-3d` Z-Clipping on Tilted Cards/Modals
- **Context:** Tilted 3D cards/modals inside nested `transform-style: preserve-3d` containers clipped into sibling planes on final MP4 renders.
- **Fix:** Flatten intermediate wrappers (`transform-style: flat`), separate layers along explicit Z-depth (`translateZ`), and verify angles in `STORYBOARD/storyboard-sheet.png`.
- **Rule:** Never nest `preserve-3d` unnecessarily across cards/modals; inspect every hero tilt statically in Step 1.5 before rendering.

## GSAP `fromTo` Missing `immediateRender: false`
- **Context:** Later `tl.fromTo(...)` tweens without `immediateRender: false` left elements (e.g. `#baton-shockwave`) stuck visible or snapped to wrong states during earlier beats.
- **Fix:** Add `immediateRender: false` to every non-initial `fromTo` tween targeting the same element and verify beat isolation in `STORYBOARD/`.
- **Rule:** Set `immediateRender: false` on all subsequent `fromTo` calls and confirm zero stuck elements at Step 1.5 before full render.
