#!/usr/bin/env python3
"""Regression test for scripts/export_video.py (local zero-credit exports).

Generates a synthetic 3 s video, runs all four modes, and verifies each output
exists, decodes, and has the expected shape (esp. 9:16 for the vertical mode).
"""
from __future__ import annotations

import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills" / "image-to-cartoon-animation" / "scripts" / "export_video.py"


def ffmpeg_exe() -> str:
    try:
        import imageio_ffmpeg

        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception as exc:  # pragma: no cover
        raise SystemExit(f"imageio-ffmpeg required: {exc}")


def probe(path: Path, ffmpeg: str) -> tuple[int, int]:
    p = subprocess.run([ffmpeg, "-hide_banner", "-i", str(path)],
                       text=True, encoding="utf-8", errors="replace", capture_output=True)
    m = re.search(r"Video:.*?,\s*(\d{2,5})x(\d{2,5})(?:[,\s])", p.stderr)
    return (int(m.group(1)), int(m.group(2))) if m else (0, 0)


def main() -> int:
    ff = ffmpeg_exe()
    with tempfile.TemporaryDirectory(prefix="export-test-") as td:
        tmp = Path(td)
        src = tmp / "src.mp4"
        subprocess.run([ff, "-y", "-v", "error", "-f", "lavfi",
                        "-i", "testsrc=size=640x360:rate=24", "-t", "3",
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", str(src)], check=True)

        cases = [
            ("gif", ".gif", (480, 270)),
            ("compress", ".mp4", (480, 270)),
            ("vertical", ".mp4", (720, 1280)),
            ("cover", ".png", (640, 360)),
        ]
        for mode, ext, expected in cases:
            out = tmp / f"out_{mode}{ext}"
            proc = subprocess.run([sys.executable, str(SCRIPT), "--input", str(src),
                                   "--output", str(out), "--mode", mode],
                                  text=True, encoding="utf-8", capture_output=True)
            assert proc.returncode == 0, f"{mode} failed: {proc.stderr}"
            assert out.is_file() and out.stat().st_size > 0, f"{mode} produced no file"
            if mode == "cover":
                from PIL import Image
                im = Image.open(out)
                im.verify()
                dims = Image.open(out).size
            else:
                dims = probe(out, ff)
            assert dims == expected, f"{mode} dims {dims} != {expected}"
            print(f"{mode}: PASS dims={dims} bytes={out.stat().st_size}")

        # invalid mode must be rejected
        proc = subprocess.run([sys.executable, str(SCRIPT), "--input", str(src),
                               "--output", str(tmp / "x.mp4"), "--mode", "bogus"],
                              text=True, encoding="utf-8", capture_output=True)
        assert proc.returncode != 0, "invalid mode should fail"
        print("invalid_mode_rejected: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
