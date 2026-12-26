# experiences/ — On-Demand Lessons Log

Read a topic file **only** when the active `workflow/workflow-N.md` step hits a difficulty, fails a gate, or needs confirmation from past builds. Do not preload.

## Topics
| Topic | File | Read when |
|---|---|---|
| Cloud render & Drive | [cloud-render.md](cloud-render.md) | Colab CLI, Chromium/Skia deps, tar bundles, `.gitignore`, Drive delivery fail or need confirmation |
| HyperFrames layout & GSAP | [hyperframes-layout.md](hyperframes-layout.md) | `hyperframes` CLI hangs, lint/layout warnings, `text_occluded`, wordmark/timeline issues |
| Audio & licensing | [audio-and-licensing.md](audio-and-licensing.md) | Music licensing, beat-drop sync, `earshot`, `master.py`, true-peak AAC clipping, `audit-motion.py` |
| Branding & QR | [branding-and-qr.md](branding-and-qr.md) | Dark-polarity contrast, UI copy fidelity, vector QR generation or MP4 decode |
| Planova v3.2 wrap | [planova-launch-v3.2.md](planova-launch-v3.2.md) | Softness vs stiffness easing, zero-whoosh audio, multi-plate batching, tooling backlog |

## Entry Rules (Keep Lean)
- Max **3 lines per entry**: `Context:` / `Fix:` / `Rule:`.
- Only log verified facts from real builds — no guesses or diaries.
- When promoting a new `workflow-N.md`, merge duplicates and prune stale entries.
