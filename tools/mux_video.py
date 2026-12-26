"""Shared video+audio muxer with AAC 256k and automatic audit-motion.py gate.

Usage:
  python tools/mux_video.py --video in.mp4 --audio final-mix-master.wav --out final.mp4 [--skip-audit]
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

WORKSPACE = Path(__file__).resolve().parent.parent
AUDIT_SCRIPT = WORKSPACE / "tools" / "audit-motion.py"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Mux silent video with mastered audio (AAC 256k, -shortest, +faststart) and run audit-motion.py."
    )
    parser.add_argument("--video", required=True, help="Input video file (e.g. MP4)")
    parser.add_argument("--audio", required=True, help="Input mastered audio file (e.g. WAV)")
    parser.add_argument("--out", required=True, help="Output muxed MP4 path")
    parser.add_argument(
        "--skip-audit",
        action="store_true",
        help="Skip running tools/audit-motion.py after muxing",
    )
    args = parser.parse_args(argv)

    video = Path(args.video)
    audio = Path(args.audio)
    out = Path(args.out)

    if not video.is_file():
        print(f"ERROR: video file not found: {video}", file=sys.stderr)
        return 2
    if not audio.is_file():
        print(f"ERROR: audio file not found: {audio}", file=sys.stderr)
        return 2

    out.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg",
        "-y",
        "-v",
        "error",
        "-i",
        str(video),
        "-i",
        str(audio),
        "-map",
        "0:v:0",
        "-map",
        "1:a:0",
        "-c:v",
        "copy",
        "-c:a",
        "aac",
        "-b:a",
        "256k",
        "-shortest",
        "-movflags",
        "+faststart",
        str(out),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print(f"ERROR: ffmpeg mux failed (exit {res.returncode}): {res.stderr.strip()}", file=sys.stderr)
        return res.returncode or 1

    print(f"MUXED={out} bytes={out.stat().st_size}")

    if args.skip_audit:
        return 0

    audit_res = subprocess.run([sys.executable, str(AUDIT_SCRIPT), str(out)])
    return audit_res.returncode


if __name__ == "__main__":
    sys.exit(main())
