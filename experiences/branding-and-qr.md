# Branding & QR

## Dark-Polarity Cobalt Contrast
- **Context:** Classic cobalt `#0047AB` failed AA contrast on obsidian `#060608` (`2.40:1`).
- **Fix:** Use luminous cobalt `#5AA2FF` (`7.76:1`) or `#7CB8FF` (`9.79:1`) on `#060608`; keep dark ink `#0F172A` on bright `#F7F9FC`/`#FFFFFF` surfaces.
- **Rule:** Always verify foreground/background contrast `>= 4.5:1` before locking palette tokens.

## Ground UI & Copy in Real Captures
- **Context:** Generic mockups feel like a test; real product labels make launch ads credible.
- **Fix:** Copy approved product screenshots into `projects/<slug>/assets/` and match real labels, colors, and states (`Dashboard`, `Focus Studio`, `Wellness Check`, `Professor Side UI`).
- **Rule:** Never invent metrics, buttons, or testimonials absent from verified product refs.

## Pure-Vector QR & Final MP4 Decode Gate
- **Context:** Raster/low-res QR crops soften under H.264 compression; missing `PIL`/`qrcode` in `.venv` blocks standard generation.
- **Fix:** Emit pure-vector SVG (`shape-rendering="crispEdges"`, quiet zone `>= 2`) from `qr_matrix.py` and decode with `cv2.QRCodeDetector()`.
- **Rule:** Always run OpenCV QR decode directly on the rendered H.264 MP4 end-card frame before marking a build done.
