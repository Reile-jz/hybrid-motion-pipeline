# design-tokens.md — Visual Identity Contract

## Polarity Pairs
- **Dark Obsidian**: Background for deep focus.
- **Cool Drafting Paper**: Background for editorial layouts.

## Palette
- **Cobalt Primary**: `#0047AB` (Default accent, caret, focus bar).
- **Vermilion Semantic**: `#E34234` (Reserved for contrast, errors, tags).

## Layout Rules
- **Grid**: Hairline grid (1px) with `+` crosshairs at intersections.
- **Safe Zones**: 9:16 and 16:9 inner safe margins (10% padding).
- **Hatch**: Diagonal hatch zones for ghosted backgrounds.

## Contrast Warning (UNFREEZED — resolve before sampling)
- Dark-background cobalt needs luminous UI contrast: classic `#0047AB` fails legibility
  on near-black obsidian such as `#060608`. Before freezing, sample the exact cobalt
  (and vermilion) hexes from the reference frames and verify text/UI contrast on the
  dark polarity. A lighter cobalt (e.g. `#3B82F6`-range) will likely be required for
  dark surfaces; keep `#0047AB` only where it sits on the light drafting-paper polarity.

## Status
- **UNSTABLE — DO NOT FREEZE YET**: starting tokens awaiting user approval. SHA256 freeze
  happens only after explicit user sign-off on sampled hexes.
