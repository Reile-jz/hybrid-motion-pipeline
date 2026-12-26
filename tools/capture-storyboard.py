"""Capture per-beat static storyboard stills and stitch STORYBOARD/storyboard-sheet.png.

Strictly writes all preview PNGs inside projects/<slug>/STORYBOARD/ (never project root or out/).
Supports:
  - hyperframes: local headless Chromium still capture (Playwright or cached HyperFrames CLI)
  - blender: writes 960x540 16-sample Cycles preview spec + stitches existing 0*.png stills
"""

from __future__ import annotations

import argparse
import glob
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import List, Tuple

import cv2
import numpy as np

WORKSPACE = Path(__file__).resolve().parent.parent
SLUG_RE = re.compile(r"^[a-z0-9_][a-z0-9_-]*$")
STILL_RE = re.compile(r"^0\d+.*\.png$", re.IGNORECASE)


def validate_project_dir(slug: str, stage: str = "lookcheck") -> Tuple[Path, Path]:
    if not SLUG_RE.match(slug):
        raise ValueError(f"Invalid --project slug: {slug!r}")
    proj_dir = WORKSPACE / "projects" / slug
    if not proj_dir.is_dir():
        raise FileNotFoundError(f"Project directory not found: {proj_dir}")
    sb_dir = proj_dir / "STORYBOARD" / stage
    sb_dir.mkdir(parents=True, exist_ok=True)
    return proj_dir, sb_dir


def parse_times(raw: str | None) -> List[float]:
    if not raw:
        return [0.5, 2.0, 4.0, 6.0, 8.0, 10.0, 12.0]
    times = []
    for part in raw.split(","):
        part = part.strip()
        if not part:
            continue
        t = float(part)
        if t < 0:
            raise ValueError(f"Timestamp must be >= 0: {t}")
        times.append(t)
    if not times:
        raise ValueError("No valid timestamps parsed from --times")
    return times


def find_hyperframes_cli() -> List[str] | None:
    local_app = os.environ.get("LOCALAPPDATA", "")
    if local_app:
        pattern = str(
            Path(local_app)
            / "npm-cache"
            / "_npx"
            / "*"
            / "node_modules"
            / "hyperframes"
            / "bin"
            / "hyperframes.mjs"
        )
        matches = sorted(glob.glob(pattern))
        node = shutil.which("node")
        if matches and node:
            return [node, matches[-1]]
    npx = shutil.which("npx")
    if npx:
        return [npx, "--yes", "hyperframes"]
    return None


def capture_hyperframes_playwright(
    index_html: Path, sb_dir: Path, times: List[float], width: int, height: int
) -> List[Path]:
    from playwright.sync_api import sync_playwright  # type: ignore

    url = index_html.resolve().as_uri()
    written: List[Path] = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        try:
            page = browser.new_page(viewport={"width": width, "height": height})
            page.goto(url, wait_until="networkidle", timeout=30000)
            for idx, t in enumerate(times, start=1):
                page.evaluate(
                    """(sec) => {
                        if (window.__hf && typeof window.__hf.seek === 'function') {
                            window.__hf.seek(sec);
                        } else if (window.gsap && window.gsap.globalTimeline) {
                            window.gsap.globalTimeline.pause(sec, false);
                        } else if (window.tl && typeof window.tl.pause === 'function') {
                            window.tl.pause(sec, false);
                        }
                    }""",
                    t,
                )
                page.wait_for_timeout(120)
                out_path = sb_dir / (f"{idx:02d}-beat-{t:.1f}s".replace(".", "p") + ".png")
                page.screenshot(path=str(out_path))
                written.append(out_path)
        finally:
            browser.close()
    return written


def capture_hyperframes_cli(
    proj_dir: Path, sb_dir: Path, times: List[float]
) -> List[Path]:
    cli = find_hyperframes_cli()
    if not cli:
        raise RuntimeError("Neither Playwright nor HyperFrames CLI is available locally.")
    at_arg = ",".join(f"{t:g}" for t in times)
    tmp_dir = Path(tempfile.mkdtemp(prefix="hf-storyboard-"))
    written: List[Path] = []
    try:
        cmd = cli + [
            "snapshot",
            "--at",
            at_arg,
            "--no-end",
            "--keep",
            "-o",
            str(tmp_dir),
            str(proj_dir),
        ]
        res = subprocess.run(cmd, cwd=proj_dir, capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(
                f"HyperFrames CLI snapshot failed (exit {res.returncode}): "
                f"{(res.stderr or res.stdout).strip()[:600]}"
            )
        for idx, t in enumerate(times, start=1):
            label_t = f"{t:g}"
            exact = tmp_dir / f"at-{label_t}s.png"
            if not exact.exists():
                # Fallback: match numerically closest at-*s.png
                candidates = []
                for p in tmp_dir.glob("at-*s.png"):
                    m = re.match(r"^at-([0-9.]+)s\.png$", p.name)
                    if m:
                        candidates.append((abs(float(m.group(1)) - t), p))
                if not candidates:
                    raise RuntimeError(
                        f"Expected snapshot at t={t}s not found in {tmp_dir}: "
                        f"{[p.name for p in tmp_dir.iterdir()]}"
                    )
                exact = sorted(candidates, key=lambda x: x[0])[0][1]
            out_path = sb_dir / (f"{idx:02d}-beat-{t:.1f}s".replace(".", "p") + ".png")
            shutil.copy2(exact, out_path)
            written.append(out_path)
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)
    return written


def write_blender_preview_spec(sb_dir: Path, width: int, height: int) -> Path:
    spec = {
        "engine": "CYCLES",
        "device": "GPU",
        "backend_preference": ["OPTIX", "CUDA"],
        "never_use_eevee_headless": True,
        "resolution": [width, height],
        "samples": 16,
        "color_format": "PNG",
        "output_dir": str(sb_dir),
        "naming_pattern": "01-beat.png .. 0N-beat.png",
        "note": "Run on Colab L4 GPU via tools/colab-render.ps1 -Renderer blender -Compute l4",
    }
    spec_path = sb_dir / "blender_preview_spec.json"
    spec_path.write_text(json.dumps(spec, indent=2) + "\n", encoding="utf-8")
    return spec_path


def find_storyboard_stills(sb_dir: Path) -> List[Path]:
    stills = [
        p
        for p in sorted(sb_dir.iterdir())
        if p.is_file() and STILL_RE.match(p.name) and p.name.lower() != "storyboard-sheet.png"
    ]
    return stills


def stitch_contact_sheet(
    sb_dir: Path, cols: int = 4, tile_w: int = 960, tile_h: int = 540
) -> Path:
    stills = find_storyboard_stills(sb_dir)
    if not stills:
        raise FileNotFoundError(
            f"No 0*.png stills found in {sb_dir} to stitch storyboard-sheet.png"
        )
    cols = max(1, min(cols, len(stills)))
    rows = math.ceil(len(stills) / cols)
    label_h = 36
    pad = 12
    cell_w = tile_w
    cell_h = tile_h + label_h
    canvas_w = cols * cell_w + (cols + 1) * pad
    canvas_h = rows * cell_h + (rows + 1) * pad
    canvas = np.full((canvas_h, canvas_w, 3), 18, dtype=np.uint8)

    for i, path in enumerate(stills):
        img = cv2.imread(str(path), cv2.IMREAD_COLOR)
        if img is None:
            raise RuntimeError(f"Failed to read image: {path}")
        resized = cv2.resize(img, (cell_w, tile_h), interpolation=cv2.INTER_AREA)
        r = i // cols
        c = i % cols
        x0 = pad + c * (cell_w + pad)
        y0 = pad + r * (cell_h + pad)
        canvas[y0 : y0 + label_h, x0 : x0 + cell_w] = (28, 30, 36)
        cv2.putText(
            canvas,
            path.name,
            (x0 + 12, y0 + 24),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65,
            (235, 238, 245),
            1,
            cv2.LINE_AA,
        )
        canvas[y0 + label_h : y0 + cell_h, x0 : x0 + cell_w] = resized

    sheet_path = sb_dir / "storyboard-sheet.png"
    ok = cv2.imwrite(str(sheet_path), canvas)
    if not ok:
        raise RuntimeError(f"Failed to write contact sheet: {sheet_path}")
    return sheet_path


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Capture static beat stills into projects/<slug>/STORYBOARD/ and stitch storyboard-sheet.png."
    )
    parser.add_argument("--project", required=True, help="Project slug under projects/")
    parser.add_argument(
        "--mode",
        choices=("hyperframes", "blender"),
        default="hyperframes",
        help="Capture mode (default: hyperframes)",
    )
    parser.add_argument(
        "--times",
        default=None,
        help="Comma-separated timestamps in seconds (e.g. 0.5,2.0,4.5,7.0)",
    )
    parser.add_argument("--cols", type=int, default=4, help="Contact sheet columns")
    parser.add_argument("--width", type=int, default=960, help="Tile/preview width")
    parser.add_argument("--height", type=int, default=540, help="Tile/preview height")
    parser.add_argument(
        "--stage",
        choices=("wireframes", "lookcheck"),
        default="lookcheck",
        help="Storyboard stage subfolder under STORYBOARD/ (default: lookcheck)",
    )
    parser.add_argument(
        "--stitch-only",
        action="store_true",
        help="Skip capture and stitch existing 0*.png stills in STORYBOARD/<stage>/",
    )
    args = parser.parse_args()

    proj_dir, sb_dir = validate_project_dir(args.project, stage=args.stage)
    print(f"STORYBOARD_DIR={sb_dir}")

    if not args.stitch_only:
        if args.mode == "blender":
            spec_path = write_blender_preview_spec(sb_dir, args.width, args.height)
            print(f"BLENDER_SPEC={spec_path}")
            if not find_storyboard_stills(sb_dir):
                print(
                    "INFO=No Blender 0*.png stills present yet; spec written. Re-run with --stitch-only after Colab preview stills download."
                )
                return 0
        else:
            index_html = proj_dir / "index.html"
            if not index_html.is_file():
                raise FileNotFoundError(f"Missing HyperFrames entry: {index_html}")
            times = parse_times(args.times)
            try:
                written = capture_hyperframes_playwright(
                    index_html, sb_dir, times, args.width, args.height
                )
                print(f"CAPTURE=playwright count={len(written)}")
            except Exception as pw_err:
                print(f"WARN=playwright unavailable ({pw_err}); trying HyperFrames CLI...")
                written = capture_hyperframes_cli(proj_dir, sb_dir, times)
                print(f"CAPTURE=hyperframes-cli count={len(written)}")

    sheet_path = stitch_contact_sheet(sb_dir, cols=args.cols, tile_w=args.width, tile_h=args.height)
    print(f"STORYBOARD_SHEET={sheet_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
