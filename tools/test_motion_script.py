#!/usr/bin/env python3
"""End-to-end tests for the zero-credit local motion script."""
from __future__ import annotations

import re
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw
import imageio_ffmpeg

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills" / "image-to-cartoon-animation" / "scripts" / "make_motion.py"


def probe(ffmpeg: str, path: Path) -> str:
    proc = subprocess.run([ffmpeg, "-hide_banner", "-i", str(path)], text=True, encoding="utf-8", errors="replace", capture_output=True)
    assert "Video: h264" in proc.stderr, proc.stderr
    return proc.stderr


def main() -> int:
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    with tempfile.TemporaryDirectory(prefix="magicbrush-motion-") as tmp:
        tmp_path = Path(tmp)
        image_path = tmp_path / "source.jpg"
        img = Image.new("RGB", (1280, 720), "#9ad9ff")
        draw = ImageDraw.Draw(img)
        draw.rectangle((0, 500, 1280, 720), fill="#72c66b")
        draw.ellipse((480, 150, 800, 470), fill="#ffb347", outline="#8a4b00", width=8)
        img.save(image_path, quality=95)

        for camera in ("push_in", "pull_out", "pan_left", "rotate", "shake", "none"):
            output = tmp_path / f"{camera}.mp4"
            proc = subprocess.run(
                [sys.executable, str(SCRIPT), "--input", str(image_path), "--output", str(output), "--camera", camera, "--duration", "1"],
                text=True, encoding="utf-8", capture_output=True,
            )
            assert proc.returncode == 0, f"{camera}: {proc.stderr}"
            assert output.is_file() and output.stat().st_size > 1000
            info = probe(ffmpeg, output)
            assert "1280x720" in info and "24 fps" in info, info
            assert "Audio:" not in info, "local still-image clip should be silent"
            print(f"{camera}: PASS")

        # Video input: bake a camera move and preserve the audio track.
        video_src = tmp_path / "ai_source.mp4"
        subprocess.run(
            [ffmpeg, "-y", "-v", "error", "-loop", "1", "-i", str(image_path), "-f", "lavfi", "-i", "sine=frequency=440:duration=2",
             "-t", "2", "-vf", "scale=960:540", "-r", "24", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", str(video_src)],
            check=True,
        )
        baked = tmp_path / "baked.mp4"
        proc = subprocess.run(
            [sys.executable, str(SCRIPT), "--input", str(video_src), "--output", str(baked), "--camera", "拉远", "--duration", "1"],
            text=True, encoding="utf-8", capture_output=True,
        )
        assert proc.returncode == 0, proc.stderr
        info = probe(ffmpeg, baked)
        assert "Audio: aac" in info, "camera bake must preserve generated video audio"
        assert re.search(r"Duration: 00:00:01\.", info), info
        print("video_input_preserves_audio: PASS")

        bad = subprocess.run(
            [sys.executable, str(SCRIPT), "--input", str(image_path), "--output", str(tmp_path / "bad.mp4"), "--camera", "环绕"],
            text=True, encoding="utf-8", capture_output=True,
        )
        assert bad.returncode != 0 and "unsupported camera" in bad.stderr
        print("unsupported_camera_rejected: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
