"""Mux video (from GitHub Actions artifact or local frames) + mastered WAV -> final MP4."""
import argparse
import os
import subprocess

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", default=None, help="Pre-rendered video-only MP4 (e.g. from CI)")
    ap.add_argument("--frames", default=os.path.join(BASE, "out", "frames"))
    ap.add_argument("--audio", default=os.path.join(BASE, "audio", "final-mix-master.wav"))
    ap.add_argument("--out", default=os.path.join(BASE, "out", "planova-blueprint-launch.mp4"))
    args = ap.parse_args()

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    if args.video:
        cmd = [
            "ffmpeg", "-y", "-v", "error", "-stats",
            "-i", args.video,
            "-i", args.audio,
            "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "copy",
            "-c:a", "aac", "-b:a", "256k",
            "-movflags", "+faststart",
            "-shortest",
            args.out,
        ]
    else:
        cmd = [
            "ffmpeg", "-y", "-v", "error", "-stats",
            "-framerate", "60", "-i", os.path.join(args.frames, "f%05d.png"),
            "-i", args.audio,
            "-c:v", "libx264", "-preset", "medium", "-crf", "17",
            "-pix_fmt", "yuv420p", "-movflags", "+faststart",
            "-c:a", "aac", "-b:a", "256k",
            "-shortest",
            args.out,
        ]
    subprocess.run(cmd, check=True)
    print("muxed:", args.out)


if __name__ == "__main__":
    main()
