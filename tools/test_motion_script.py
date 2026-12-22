#!/usr/bin/env python3
"""End-to-end tests for the zero-credit local motion script.

Beyond probing the MP4 container, this suite measures actual pixels from the
first and last frames. It guards against the v1.10.0 bug where 不运镜/旋转/
轻晃/平移 silently cropped the picture to 1.35x and 平移 pushed the subject
out of frame.
"""
from __future__ import annotations

import math
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw
import imageio_ffmpeg

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills" / "image-to-cartoon-animation" / "scripts" / "make_motion.py"
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
STEP = 4


def probe(ffmpeg: str, path: Path) -> str:
    proc = subprocess.run([ffmpeg, "-hide_banner", "-i", str(path)], text=True, encoding="utf-8", errors="replace", capture_output=True)
    assert "Video: h264" in proc.stderr, proc.stderr
    return proc.stderr


def make_source(path: Path) -> None:
    img = Image.new("RGB", (1280, 720), "#9ad9ff")
    d = ImageDraw.Draw(img)
    d.rectangle((0, 500, 1280, 720), fill="#72c66b")
    # asymmetric markers: 128 px wide at 16% and 74% of the width
    d.rectangle((204, 259, 332, 387), fill="#e02020")
    d.rectangle((947, 259, 1075, 387), fill="#10a010")
    img.save(path, quality=98)


def frames_from(video: Path, out_dir: Path) -> list[Image.Image]:
    out_dir.mkdir(parents=True, exist_ok=True)
    subprocess.run([FFMPEG, "-y", "-v", "error", "-i", str(video),
                    "-fps_mode", "passthrough", str(out_dir / "f%03d.png")], check=True)
    return [Image.open(f).convert("RGB") for f in sorted(out_dir.glob("f*.png"))]


def marker(frame: Image.Image, which: str):
    px = frame.load()
    w, h = frame.size
    xs: list[int] = []
    ys: list[int] = []
    for y in range(0, h, STEP):
        for x in range(0, w, STEP):
            r, g, b = px[x, y]
            hit = (r > 150 and g < 90 and b < 90) if which == "red" else (g > 110 and r < 90 and b < 90)
            if hit:
                xs.append(x)
                ys.append(y)
    if not xs:
        return None
    return {
        "cx": (min(xs) + max(xs)) / 2,
        "cy": (min(ys) + max(ys)) / 2,
        "width": max(xs) - min(xs) + STEP,
    }


def angle_delta(frame_a: Image.Image, frame_b: Image.Image) -> float:
    a, b = marker(frame_a, "red"), marker(frame_a, "green")
    c, d = marker(frame_b, "red"), marker(frame_b, "green")
    assert all((a, b, c, d)), "markers must stay visible in both frames"
    ang = lambda p, q: math.degrees(math.atan2(q["cy"] - p["cy"], q["cx"] - p["cx"]))
    return ang(c, d) - ang(a, b)


def max_jitter(frames: list[Image.Image]) -> float:
    base = marker(frames[0], "red")
    assert base
    worst = 0.0
    for f in frames:
        m = marker(f, "red")
        assert m
        worst = max(worst, math.dist((m["cx"], m["cy"]), (base["cx"], base["cy"])))
    return worst


def run_script(src: Path, out: Path, camera: str, duration: float = 1.0) -> None:
    proc = subprocess.run([sys.executable, str(SCRIPT), "--input", str(src), "--output", str(out),
                           "--camera", camera, "--duration", str(duration)],
                          text=True, encoding="utf-8", capture_output=True)
    assert proc.returncode == 0, f"{camera}: {proc.stderr}"


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="magicbrush-motion-") as tmp:
        tmp_path = Path(tmp)
        image_path = tmp_path / "source.jpg"
        make_source(image_path)

        clips = {}
        # Use the exact Chinese strings the card submits.
        for chip in ("推近", "拉远", "平移", "旋转", "轻晃", "不运镜"):
            output = tmp_path / f"{chip}.mp4"
            run_script(image_path, output, chip)
            info = probe(FFMPEG, output)
            assert "1280x720" in info and "24 fps" in info, info
            assert "Audio:" not in info, "local still-image clip should be silent"
            clips[chip] = frames_from(output, tmp_path / chip)
            assert len(clips[chip]) == 24, len(clips[chip])
            print(f"{chip}: container PASS")

        # 不运镜 must be the full original framing: 128 px marker, no movement.
        still = clips["不运镜"]
        m0, m1 = marker(still[0], "red"), marker(still[-1], "red")
        assert m0 and m1 and 120 <= m0["width"] <= 136, m0
        assert max_jitter(still) <= 2.0, max_jitter(still)
        print("不运镜: original framing PASS (marker 128px, 0px drift)")

        # 推近 / 拉远 must visibly change scale in the right direction.
        push = clips["推近"]
        p0, p1 = marker(push[0], "red"), marker(push[-1], "red")
        assert p0 and p1 and p1["width"] / p0["width"] >= 1.08, (p0, p1)
        pull = clips["拉远"]
        q0, q1 = marker(pull[0], "red"), marker(pull[-1], "red")
        assert q0 and q1 and q1["width"] / q0["width"] <= 0.93, (q0, q1)
        print(f"推近/拉远: scale PASS ({p0['width']}px -> {p1['width']}px / {q0['width']}px -> {q1['width']}px)")

        # 平移: content travels right (camera pans left), subject stays visible at both ends.
        pan = clips["平移"]
        r0, r1 = marker(pan[0], "red"), marker(pan[-1], "red")
        assert r0 and r1 and r1["cx"] - r0["cx"] >= 120, (r0, r1)
        assert abs(r1["width"] - r0["width"]) <= 6, (r0, r1)
        print(f"平移: direction and framing PASS ({r1['cx'] - r0['cx']:.0f}px travel)")

        # 旋转: measurable tilt, no crop explosion.
        rotate = clips["旋转"]
        delta = angle_delta(rotate[0], rotate[-1])
        assert abs(delta) >= 4.0, delta
        w0 = marker(rotate[0], "red")["width"]
        assert 120 <= w0 <= 160, w0
        print(f"旋转: angle PASS ({delta:.1f} degrees)")

        # 轻晃: real jitter, but no accumulated drift.
        shake = clips["轻晃"]
        jitter = max_jitter(shake)
        assert 5.0 <= jitter <= 30.0, jitter
        print(f"轻晃: jitter PASS ({jitter:.1f}px)")

        # Video input: bake 拉远, preserve audio AND source resolution, really zoom out.
        video_src = tmp_path / "ai_source.mp4"
        subprocess.run(
            [FFMPEG, "-y", "-v", "error", "-loop", "1", "-i", str(image_path), "-f", "lavfi",
             "-i", "sine=frequency=440:duration=2", "-t", "2", "-vf", "scale=960:540", "-r", "24",
             "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", str(video_src)], check=True,
        )
        baked = tmp_path / "baked.mp4"
        run_script(video_src, baked, "拉远")
        info = probe(FFMPEG, baked)
        assert "Audio: aac" in info, "camera bake must preserve generated video audio"
        assert "960x540" in info, "baking must not fake-upscale the AI clip"
        assert re.search(r"Duration: 00:00:01\.", info), info
        baked_frames = frames_from(baked, tmp_path / "baked")
        b0, b1 = marker(baked_frames[0], "red"), marker(baked_frames[-1], "red")
        assert b0 and b1 and b1["width"] / b0["width"] <= 0.93, (b0, b1)
        print("video_bake: audio + resolution + zoom PASS")

        bad = subprocess.run(
            [sys.executable, str(SCRIPT), "--input", str(image_path), "--output", str(tmp_path / "bad.mp4"), "--camera", "环绕"],
            text=True, encoding="utf-8", capture_output=True,
        )
        assert bad.returncode != 0 and "unsupported camera" in bad.stderr
        print("unsupported_camera_rejected: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
