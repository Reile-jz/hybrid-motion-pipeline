# audio-transient-spec.md — Audio Engineering Contract

## Levels
- **Music (soundtrack)**: Dynamic bed, mastered to `-14.0 LUFS`.
- **SFX (earshot/real-sound)**: transient-locked, `<= -1.0 dBTP`.

## Logic
- **Apex Lock**: Align SFX `--apex` to visual wipe/flip frame.
- **Wipe-Sync**: Tolerance max 1 frame (33ms at 30fps).
