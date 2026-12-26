# workflow/ — Versioned Production Baselines

## Versioning Rules
- **Always run the latest version**: highest-numbered `workflow-N.md` (currently **[workflow-3.md](workflow-3.md)**; `workflow-1.md` and `workflow-2.md` archived/untouched).
- **Never overwrite or delete older versions**: keep `workflow-1.md` and `workflow-2.md` intact. When improving the baseline, create `workflow-(N+1).md` with a short `Changes from workflow-N` line at the top.
- **Stay lean (~1 page max)**: each step names only what to decide, the exact skill(s) to load lazily, the exit check, and a **conditional** `experiences/` pointer.
- **Conditional lookup rule**: open `experiences/<topic>.md` **only** if a step fails, feels uncertain, or needs confirmation from past runs.
