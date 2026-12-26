---
trigger: always_on
---
# Concise output (token budget guard)

- Skip prose recaps and summaries of work already visible in tool output.
- Never paste a file back unchanged; show only the diff, or the changed paths.
- Report exactly three things: (1) changed/created file paths, (2) command and gate results (exit codes, LUFS/dBTP, frame counts, pass/fail), (3) blockers needing a human decision.
- One line per item. No headers or bullet nesting for trivial lists.
- If a step produced no change, say "no change" — do not describe what would have happened.
