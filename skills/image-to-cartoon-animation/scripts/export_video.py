#!/usr/bin/env python3
"""Local, zero-credit post-processing for a finished animation video.

Four modes (all local FFmpeg, no VideoGen credits):
  gif       -> animated GIF, sized for sharing in chat groups
  compress  -> smaller H.264 MP4 (lower bitrate / resolution)
  vertical  -> 9:16 portrait MP4 with blurred background fill (for short-video apps)
  cover     -> a single still image (PNG) from a frame of the video

Usage:
  python export_video.py --input <video> --output <path> --mode <mode> [--width 480] [--quality 6]
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

SUFFIX = {
    "gif": ".gif",
    "compress": ".mp4",
    "vertical": ".mp4",
    "cover": ".png",
}


def ffmpeg_exe() -> str:
    env = os.environ.get("FFMPEG_BIN")
    if env and Path(env).is_file():
        return env
    local = shutil.which("ffmpeg")
    if local:
        return local
    try:
        import imageio_ffmpeg

        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception as exc:
        raise RuntimeError("未找到 FFmpeg，请安装 imageio-ffmpeg 或提供 FFMPEG_BIN") from exc


def probe_size(path: Path, ffmpeg: str) -> tuple[int, int]:
    import re

    proc = subprocess.run(
        [ffmpeg, "-hide_banner", "-i", str(path)],
        text=True, encoding="utf-8", errors="replace", capture_output=True,
    )
    match = re.search(r"Video:.*?,\s*(\d{2,5})x(\d{2,5})(?:[,\s])", proc.stderr)
    if not match:
        raise RuntimeError(f"无法读取视频尺寸：{path}")
    return int(match.group(1)), int(match.group(2))


def ensure_parent(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)


def run_gif(src: Path, dst: Path, ffmpeg: str, width: int, quality: int) -> None:
    # palettegen + paletteuse gives clean colors; width capped for chat sharing.
    w = width if width % 2 == 0 else width - 1
    vf = (
        f"scale={w}:-1:flags=lanczos,split[s0][s1];"
        "[s0]palettegen=max_colors=256[p];[s1][p]paletteuse=dither=bayer"
    )
    cmd = [ffmpeg, "-y", "-v", "error", "-i", str(src), "-vf", vf, "-loop", "0", str(dst)]
    subprocess.run(cmd, check=True)


def run_compress(src: Path, dst: Path, ffmpeg: str, width: int, quality: int) -> None:
    # CRF-based single pass, capped width, faststart for sharing.
    w = width if width % 2 == 0 else width - 1
    vf = f"scale='min({w},iw)':-2"
    crf = max(18, min(32, 23 + (quality - 5)))
    cmd = [
        ffmpeg, "-y", "-v", "error", "-i", str(src),
        "-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", str(crf),
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "96k",
        "-movflags", "+faststart", str(dst),
    ]
    subprocess.run(cmd, check=True)


def run_vertical(src: Path, dst: Path, ffmpeg: str, width: int, quality: int) -> None:
    # 9:16 portrait: fit whole frame, fill the rest with a blurred copy.
    fw, fh = probe_size(src, ffmpeg)
    target_w, target_h = 720, 1280
    scale = min(target_w / fw, target_h / fh)
    w = int(fw * scale) // 2 * 2
    h = int(fh * scale) // 2 * 2
    vf = (
        f"[0:v]scale={w}:{h}[fg];"
        f"[0:v]scale={target_w}:{target_h}:force_original_aspect_ratio=increase,"
        f"crop={target_w}:{target_h},boxblur=20:2[bg];"
        f"[bg][fg]overlay=(W-w)/2:(H-h)/2:format=auto,format=yuv420p"
    )
    cmd = [
        ffmpeg, "-y", "-v", "error", "-i", str(src),
        "-filter_complex", vf,
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
        "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", str(dst),
    ]
    subprocess.run(cmd, check=True)


def run_cover(src: Path, dst: Path, ffmpeg: str, width: int, quality: int) -> None:
    # Grab a frame near the middle of the clip as a still cover/avatar.
    proc = subprocess.run(
        [ffmpeg, "-hide_banner", "-i", str(src)],
        text=True, encoding="utf-8", errors="replace", capture_output=True,
    )
    import re

    dur_m = re.search(r"Duration:\s*(\d+):(\d+):([\d.]+)", proc.stderr)
    if dur_m:
        hours, mins, secs = dur_m.group(1), dur_m.group(2), float(dur_m.group(3))
        mid = int(hours) * 3600 + int(mins) * 60 + secs
        mid = max(0.1, mid / 2.0)
    else:
        mid = 0.1
    cmd = [
        ffmpeg, "-y", "-v", "error", "-ss", f"{mid:.2f}", "-i", str(src),
        "-frames:v", "1", str(dst),
    ]
    subprocess.run(cmd, check=True)


MODES = {
    "gif": run_gif,
    "compress": run_compress,
    "vertical": run_vertical,
    "cover": run_cover,
}


def main() -> int:
    ap = argparse.ArgumentParser(description="Local zero-credit video export (gif/compress/vertical/cover).")
    ap.add_argument("--input", required=True, help="source video path")
    ap.add_argument("--output", required=True, help="output path (extension optional; added per mode)")
    ap.add_argument("--mode", required=True, choices=sorted(MODES), help="export mode")
    ap.add_argument("--width", type=int, default=480, help="gif/compress width cap (default 480)")
    ap.add_argument("--quality", type=int, default=5, help="quality hint 1-9 (default 5)")
    args = ap.parse_args()

    src = Path(args.input)
    if not src.is_file():
        print(f"ERROR: input not found: {src}", file=sys.stderr)
        return 2
    dst = Path(args.output)
    if dst.suffix.lower() != SUFFIX[args.mode]:
        dst = dst.with_suffix(SUFFIX[args.mode])
    ensure_parent(dst)
    ffmpeg = ffmpeg_exe()

    try:
        MODES[args.mode](src, dst, ffmpeg, args.width, args.quality)
    except subprocess.CalledProcessError as exc:
        print(f"ERROR: ffmpeg failed in {args.mode} mode: {exc}", file=sys.stderr)
        return 1
    except RuntimeError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    size = dst.stat().st_size if dst.is_file() else 0
    print(f"OK mode={args.mode} output={dst} bytes={size}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
