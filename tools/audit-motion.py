#!/usr/bin/env python3
"""audit-motion.py - deterministic media + purity gate for the Motion Design workspace.

Deterministic code wall (ICM factory). Checks (ffmpeg/ffprobe + stdlib only):
  - Video: resolution, fps, duration, codec, audio stream presence (ffprobe).
  - Loudness: integrated LUFS (flag outside -14.0 +/- 1.0) and true peak dBTP
    (flag > -1.0) via `ffmpeg -af ebur128=peak=true`.
  - Optional HTML/SVG/CSS/JS purity (`--source <file|dir>`): duplicate id=""
    attributes, forbidden tokens (<filter, feGaussianBlur, Math.random, Date.now,
    <animate, <set), FAIL on requestAnimationFrame / Timer.getDelta /
    backdrop-filter, and WARN on nested preserve-3d or .fromTo( lacking
    immediateRender: false.

Usage:
  python audit-motion.py [media...] [--source <file|dir>] [--json]

Exit codes: 0 = all checks pass (warnings allowed); 1 = one or more failures; 2 = usage/launch error.
Loudness checks are skipped for non-audio-stream media with a note (not a failure).
"""

import argparse
import json
import os
import re
import subprocess
import sys

# Frozen thresholds (contracts/audio-transient-spec.md)
TARGET_LUFS = -14.0
LUFS_TOLERANCE = 1.0
MAX_DBTP = -1.0

FFMPEG = "ffmpeg"
FFPROBE = "ffprobe"

PURITY_FORBIDDEN = [
    "<filter",
    "feGaussianBlur",
    "Math.random",
    "Date.now",
    "<animate",
    "<set",
]
HARD_FAIL_PATTERNS = [
    ("requestAnimationFrame", re.compile(r"\brequestAnimationFrame\b")),
    ("Timer.getDelta", re.compile(r"\bTimer\.getDelta\b")),
    ("backdrop-filter", re.compile(r"\bbackdrop-filter\s*:")),
]
PRESERVE_3D_RE = re.compile(r"transform-style\s*:\s*preserve-3d", re.IGNORECASE)
FROM_TO_RE = re.compile(r"\.fromTo\s*\(")
SOURCE_EXTS = (".html", ".svg", ".htm", ".css", ".js", ".mjs")
SKIP_DIRS = {"node_modules", "vendor", ".git", "__pycache__", "out", "STORYBOARD"}
ID_RE = re.compile(r"""\bid\s*=\s*(['"])(.*?)\1""", re.IGNORECASE)


def run(cmd):
    """Run a command, return (exit_code, stdout, stderr)."""
    try:
        p = subprocess.run(
            cmd, capture_output=True, text=True, encoding="utf-8", errors="replace"
        )
        return p.returncode, p.stdout or "", p.stderr or ""
    except FileNotFoundError as e:
        return 2, "", str(e)


def ffprobe_check(path):
    """ffprobe: resolution, fps, duration, codec, audio stream presence."""
    code, out, err = run([
        FFPROBE, "-v", "error", "-print_format", "json",
        "-show_streams", "-show_format", path,
    ])
    if code != 0:
        return {"check": "ffprobe", "status": "FAIL", "detail": f"ffprobe exit {code}: {err.strip()[:300]}"}

    try:
        data = json.loads(out)
    except json.JSONDecodeError as e:
        return {"check": "ffprobe", "status": "FAIL", "detail": f"unparsable ffprobe JSON: {e}"}

    streams = data.get("streams", [])
    fmt = data.get("format", {})
    videos = [s for s in streams if s.get("codec_type") == "video"]
    audios = [s for s in streams if s.get("codec_type") == "audio"]

    problems = []
    info = {}
    if not videos:
        # Audio-only media (WAV etc.) is valid; resolution/fps checks simply don't apply.
        info["video"] = "none (audio-only media)"
    else:
        v = videos[0]
        # Reparse fps as a fraction; non-integer ratios (e.g. 0/0) are a failure.
        fps_raw = v.get("avg_frame_rate") or v.get("r_frame_rate") or ""
        try:
            num, den = fps_raw.split("/")
            fps = round(float(num) / float(den), 3) if float(den) != 0 else 0.0
        except (ValueError, ZeroDivisionError):
            fps = 0.0
        if fps <= 0:
            problems.append(f"unreadable fps ({fps_raw!r})")
        duration = float(fmt.get("duration") or v.get("duration") or 0)
        if duration <= 0:
            problems.append("unreadable duration")
        info.update({
            "resolution": f"{v.get('width')}x{v.get('height')}",
            "codec": v.get("codec_name"),
            "fps": fps,
            "duration_s": round(duration, 3),
            "pix_fmt": v.get("pix_fmt"),
        })
    info["has_audio"] = bool(audios)
    if audios:
        info["audio_codec"] = audios[0].get("codec_name")
        info["audio_sample_rate"] = audios[0].get("sample_rate")

    status = "FAIL" if problems else "PASS"
    detail = "; ".join(problems) if problems else "ok"
    return {"check": "ffprobe", "status": status, "detail": detail, "info": info}


def ebur128_check(path):
    """ffmpeg ebur128: integrated LUFS and true peak dBTP with pass/fail flags."""
    code, out, err = run([
        FFMPEG, "-nostats", "-hide_banner",
        "-i", path,
        "-af", "ebur128=peak=true",
        "-f", "null", "-",
    ])
    combined = (out or "") + (err or "")
    if code != 0:
        return {"check": "ebur128", "status": "FAIL", "detail": f"ffmpeg exit {code}: {combined.strip()[-300:]}"}

    # ffmpeg prints progressive frames and a final Summary: block with "I: -15.7 LUFS"
    # and "Peak: -2.7 dBFS" (older/newer builds may print dBTP). Take the final values.
    summary_idx = combined.rfind("Summary:")
    scan = combined[summary_idx:] if summary_idx != -1 else combined
    lufs = None
    dbtp = None
    i_matches = re.findall(r"\bI:\s*(-?\d+(?:\.\d+)?)\s*LUFS", scan)
    if i_matches:
        lufs = float(i_matches[-1])
    p_matches = re.findall(r"Peak:\s*(-?\d+(?:\.\d+)?)\s*(?:dBTP|dBFS)", scan)
    if p_matches:
        dbtp = float(p_matches[-1])

    if lufs is None:
        return {"check": "ebur128", "status": "SKIP",
                "detail": "no integrated loudness in ebur128 output (no audio stream?)"}

    problems = []
    if not (TARGET_LUFS - LUFS_TOLERANCE) <= lufs <= (TARGET_LUFS + LUFS_TOLERANCE):
        problems.append(f"LUFS {lufs} outside {TARGET_LUFS} +/- {LUFS_TOLERANCE}")
    if dbtp is not None and dbtp > MAX_DBTP:
        problems.append(f"true peak {dbtp} dBTP above {MAX_DBTP}")

    return {
        "check": "ebur128",
        "status": "FAIL" if problems else "PASS",
        "detail": "; ".join(problems) if problems else "ok",
        "info": {"integrated_lufs": lufs, "true_peak_dbtp": dbtp,
                 "target": TARGET_LUFS, "tolerance": LUFS_TOLERANCE, "max_dbtp": MAX_DBTP},
    }


def purity_check(path):
    """Static HTML/SVG/CSS/JS purity & anti-slop scan. Recurses into directories."""
    if os.path.isdir(path):
        results = []
        for root, dirs, files in os.walk(path):
            dirs[:] = [d for d in sorted(dirs) if d not in SKIP_DIRS]
            for name in sorted(files):
                if name.lower().endswith(SOURCE_EXTS):
                    results.append(purity_check(os.path.join(root, name)))
        merged_ids = {}
        findings = []
        warnings = []
        for r in results:
            d = r["detail"]
            findings.extend(d.get("findings", []))
            warnings.extend(d.get("warnings", []))
            for fid, count in d.get("duplicate_ids", {}).items():
                merged_ids[f"{r['path']}::{fid}"] = count
        return {
            "check": "purity",
            "status": "FAIL" if findings or merged_ids else ("WARN" if warnings else "PASS"),
            "path": path,
            "detail": {"findings": findings, "warnings": warnings, "duplicate_ids": merged_ids},
        }

    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            text = f.read()
    except OSError as e:
        return {
            "check": "purity",
            "path": path,
            "status": "FAIL",
            "detail": {"findings": [f"unreadable: {e}"], "warnings": [], "duplicate_ids": {}},
        }

    lines = text.splitlines()
    findings = [tok for tok in PURITY_FORBIDDEN if tok in text]
    warnings = []

    # Line-level hard FAIL patterns (determinism + CPU-heavy CSS blur)
    for idx, line in enumerate(lines, start=1):
        for label, pat in HARD_FAIL_PATTERNS:
            if pat.search(line):
                findings.append(f"{path}:{idx}: forbidden {label}")

    # WARN: nested/multiple transform-style: preserve-3d in the same file
    p3d_lines = [idx for idx, line in enumerate(lines, start=1) if PRESERVE_3D_RE.search(line)]
    if len(p3d_lines) >= 2:
        warnings.append(
            f"{path}:{p3d_lines[1]}: multiple/nested transform-style: preserve-3d (lines {p3d_lines})"
        )

    # WARN: GSAP .fromTo( lacking immediateRender: false within its call window
    fromto_matches = list(FROM_TO_RE.finditer(text))
    for n, m in enumerate(fromto_matches, start=1):
        line_no = text.count("\n", 0, m.start()) + 1
        window = text[m.start() : m.start() + 360]
        if "immediateRender" not in window or not re.search(r"immediateRender\s*:\s*false", window):
            warnings.append(
                f"{path}:{line_no}: .fromTo( #{n} missing immediateRender: false"
            )

    # Duplicate id="" attributes across HTML/SVG documents.
    dup = {}
    if path.lower().endswith((".html", ".svg", ".htm")):
        ids = [m.group(2) for m in ID_RE.finditer(text)]
        for i in set(ids):
            if ids.count(i) > 1:
                dup[i] = ids.count(i)

    status = "FAIL" if findings or dup else ("WARN" if warnings else "PASS")
    detail = {"findings": findings, "warnings": warnings, "duplicate_ids": dup}
    return {"check": "purity", "path": path, "status": status, "detail": detail}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Motion Design media + purity gate")
    ap.add_argument("media", nargs="*", help="media file(s) to audit (video/audio)")
    ap.add_argument("--source", help="optional HTML/SVG/CSS/JS file or directory for purity check")
    ap.add_argument("--json", action="store_true", help="emit JSON instead of text")
    args = ap.parse_args(argv)

    if not args.media and not args.source:
        ap.error("Provide at least one media file or --source <file|dir>.")

    results = []
    failed = False

    for media in args.media:
        if not os.path.isfile(media):
            results.append({"path": media, "status": "FAIL",
                            "checks": [{"check": "exists", "status": "FAIL", "detail": "file not found"}]})
            failed = True
            continue

        checks = [ffprobe_check(media)]
        # Loudness only makes sense when an audio stream exists; probe first.
        probe = checks[0]
        if probe.get("info", {}).get("has_audio"):
            checks.append(ebur128_check(media))
        elif probe.get("info", {}).get("video", "").startswith("none"):
            checks.append({"check": "ebur128", "status": "FAIL",
                           "detail": "no audio AND no video stream; nothing to audit"})
        else:
            checks.append({"check": "ebur128", "status": "SKIP",
                           "detail": "no audio stream; loudness check not applicable"})

        ok = all(c["status"] == "PASS" or c["status"] == "SKIP" for c in checks)
        results.append({"path": media, "status": "PASS" if ok else "FAIL", "checks": checks})
        if not ok:
            failed = True

    if args.source:
        pr = purity_check(args.source)
        results.append(pr)
        if pr["status"] == "FAIL":
            failed = True

    if args.json:
        print(json.dumps({"results": results, "overall": "FAIL" if failed else "PASS"}, indent=2))
    else:
        for r in results:
            print(f"[{r['status']}] {r.get('path', '')}")
            for c in r.get("checks", []):
                line = f"  {c['status']:<4} {c['check']}: {c['detail']}"
                if "info" in c:
                    line += f" | {c['info']}"
                print(line)
            if r.get("check") == "purity":
                d = r.get("detail", {})
                for item in d.get("findings", []):
                    print(f"  FAIL purity: {item}")
                for fid, cnt in d.get("duplicate_ids", {}).items():
                    print(f"  FAIL duplicate_id: {fid} (x{cnt})")
                for item in d.get("warnings", []):
                    print(f"  WARN purity: {item}")
        print(f"OVERALL: {'FAIL' if failed else 'PASS'}")

    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
