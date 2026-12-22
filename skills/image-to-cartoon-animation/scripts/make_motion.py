#!/usr/bin/env python3
"""Create deterministic camera motion locally, without VideoGen credits.

Input:  an image (for the local light-motion path) or a generated MP4 (to bake
        the selected camera move onto an AI character clip).
Output: a 24 fps H.264 MP4; original audio is preserved when input is a video.

Supported camera moves: push_in, pull_out, pan_left, pan_right, rotate, shake,
none. These are 2D transforms, not true 3D camera moves.
"""
from __future__ import annotations

import argparse
import math
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

try:
    from PIL import Image, ImageOps
except ImportError:
    print("ERROR: Pillow is required. Install with: python -m pip install pillow", file=sys.stderr)
    raise SystemExit(2)

FPS = 24
DEFAULT_DURATION = 5.0
CAMERA_ALIASES = {
    "push_in": "push_in",
    "pull_out": "pull_out",
    "pan_left": "pan_left",
    "pan_right": "pan_right",
    "rotate": "rotate",
    "shake": "shake",
    "none": "none",
    "推近": "push_in",
    "拉远": "pull_out",
    "向左平移": "pan_left",
    "平移": "pan_left",
    "向右平移": "pan_right",
    "旋转": "rotate",
    "轻晃": "shake",
    "不运镜": "none",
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


def target_size(width: int, height: int) -> tuple[int, int]:
    """Keep aspect ratio, fit in 1280 long side and about 0.92 MP, force even."""
    long_side = 1280.0
    max_pixels = 921600.0
    scale = min(long_side / max(width, height), math.sqrt(max_pixels / (width * height)))
    w = max(2, int(round(width * scale / 2)) * 2)
    h = max(2, int(round(height * scale / 2)) * 2)
    return w, h


def probe_video_size(path: Path, ffmpeg: str) -> tuple[int, int]:
    proc = subprocess.run([ffmpeg, "-hide_banner", "-i", str(path)], text=True, encoding="utf-8", errors="replace", capture_output=True)
    match = re.search(r"Video:.*?,\s*(\d{2,5})x(\d{2,5})(?:[,\s])", proc.stderr)
    if not match:
        raise RuntimeError(f"无法读取视频尺寸：{path}")
    return int(match.group(1)), int(match.group(2))


def ease(t: float) -> float:
    return t * t * (3.0 - 2.0 * t)


def render_camera(base: Image.Image, out_size: tuple[int, int], camera: str, t: float) -> Image.Image:
    """Render one frame. Zoom 1.0 always means the FULL source framing.

    `base` is the source fitted to an overscan canvas (1.35x output, except for
    `none`). A crop of width `sw / zoom` therefore shows `1 / zoom` of the
    source. Earlier versions cropped a fixed `w x h` window for pan/shake/
    rotate/none, which silently zoomed the picture in by 1.35x and cut off the
    edges. All cameras below share the same zoom model now.
    """
    w, h = out_size
    sw, sh = base.size
    cx, cy = sw / 2.0, sh / 2.0

    def box_for(zoom: float) -> list[float]:
        bw, bh = sw / zoom, sh / zoom
        return [cx - bw / 2.0, cy - bh / 2.0, cx + bw / 2.0, cy + bh / 2.0]

    box = box_for(1.0)

    if camera == "push_in":
        box = box_for(1.0 + 0.12 * ease(t))
    elif camera == "pull_out":
        box = box_for(1.12 - 0.12 * ease(t))
    elif camera in ("pan_left", "pan_right"):
        zoom = 1.15  # leave a 15% travel margin so neither end cuts the subject
        bw, bh = sw / zoom, sh / zoom
        margin_x = (sw - bw) / 2.0
        direction = 1.0 if camera == "pan_left" else -1.0
        shift = direction * margin_x * (1.0 - 2.0 * ease(t))
        box = [cx - bw / 2.0 + shift, cy - bh / 2.0, cx + bw / 2.0 + shift, cy + bh / 2.0]
    elif camera == "shake":
        zoom = 1.04  # small margin for the jitter; framing stays near the full image
        bw, bh = sw / zoom, sh / zoom
        dx = bw * 0.010 * math.sin(2.0 * math.pi * t * 2.5)
        dy = bh * 0.009 * math.sin(2.0 * math.pi * t * 3.2)
        box = [cx - bw / 2.0 + dx, cy - bh / 2.0 + dy, cx + bw / 2.0 + dx, cy + bh / 2.0 + dy]
    elif camera == "rotate":
        zoom = 1.12  # margin so the 3-degree rotation never exposes black corners
        bw, bh = sw / zoom, sh / zoom
        angle = -3.0 + 6.0 * ease(t)
        rotated = base.rotate(angle, resample=Image.Resampling.BICUBIC, expand=False)
        return rotated.crop((
            int(round(cx - bw / 2.0)), int(round(cy - bh / 2.0)),
            int(round(cx + bw / 2.0)), int(round(cy + bh / 2.0)),
        )).resize((w, h), Image.Resampling.LANCZOS)

    return base.crop(tuple(int(round(v)) for v in box)).resize((w, h), Image.Resampling.LANCZOS)


def overscan_factor(camera: str) -> float:
    """`none` needs no overscan; all moving cameras need a 1.35x canvas."""
    return 1.0 if camera == "none" else 1.35


def encoder_cmd(ffmpeg: str, output: Path, out_size: tuple[int, int], audio_source: Path | None) -> list[str]:
    w, h = out_size
    cmd = [
        ffmpeg, "-y", "-v", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-",
    ]
    if audio_source is not None:
        cmd += ["-i", str(audio_source), "-map", "0:v:0", "-map", "1:a:0?", "-c:a", "aac", "-b:a", "128k", "-shortest"]
    else:
        cmd += ["-an"]
    cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(output)]
    return cmd


def write_image_frames(ffmpeg: str, source: Path, output: Path, camera: str, duration: float) -> None:
    img = Image.open(source).convert("RGB")
    out_size = target_size(*img.size)
    w, h = out_size
    factor = overscan_factor(camera)
    sw, sh = int(round(w * factor / 2)) * 2, int(round(h * factor / 2)) * 2
    base = ImageOps.fit(img, (sw, sh), method=Image.Resampling.LANCZOS)
    total = max(2, int(round(duration * FPS)))
    proc = subprocess.Popen(encoder_cmd(ffmpeg, output, out_size, None), stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    assert proc.stdin is not None
    try:
        for index in range(total):
            t = index / (total - 1)
            frame = render_camera(base, out_size, camera, t)
            proc.stdin.write(frame.tobytes())
        proc.stdin.close()
        err = proc.stderr.read().decode("utf-8", errors="replace") if proc.stderr else ""
        code = proc.wait()
        if code != 0:
            raise RuntimeError(f"FFmpeg 编码失败：{err.strip()}")
    except Exception:
        proc.kill()
        raise


def write_video_frames(ffmpeg: str, source: Path, output: Path, camera: str, duration: float) -> None:
    src_w, src_h = probe_video_size(source, ffmpeg)
    out_size = target_size(src_w, src_h)
    # Never fake-upscale an AI clip: keeping the source resolution is sharper.
    if src_w <= out_size[0] and src_h <= out_size[1]:
        out_size = (src_w - src_w % 2, src_h - src_h % 2)
    w, h = out_size
    factor = overscan_factor(camera)
    sw, sh = int(round(w * factor / 2)) * 2, int(round(h * factor / 2)) * 2
    total = max(2, int(round(duration * FPS)))
    frame_bytes = sw * sh * 3
    decoder = subprocess.Popen(
        [ffmpeg, "-v", "error", "-i", str(source), "-t", f"{duration:.3f}", "-vf", f"fps={FPS},scale={sw}:{sh}:flags=lanczos", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    )
    encoder = subprocess.Popen(encoder_cmd(ffmpeg, output, out_size, source), stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    assert decoder.stdout is not None and encoder.stdin is not None
    last = None
    try:
        for index in range(total):
            raw = decoder.stdout.read(frame_bytes)
            if len(raw) == frame_bytes:
                last = Image.frombytes("RGB", (sw, sh), raw)
            elif last is None:
                raise RuntimeError("视频没有可解码的画面")
            t = index / (total - 1)
            encoder.stdin.write(render_camera(last, out_size, camera, t).tobytes())
        encoder.stdin.close()
        decoder.stdout.close()
        decoder.kill()
        decoder.wait()
        err = encoder.stderr.read().decode("utf-8", errors="replace") if encoder.stderr else ""
        code = encoder.wait()
        if code != 0:
            raise RuntimeError(f"FFmpeg 编码失败：{err.strip()}")
    except Exception:
        decoder.kill()
        encoder.kill()
        raise


def main() -> int:
    parser = argparse.ArgumentParser(description="本地生成确定性镜头动效，不消耗 VideoGen 积分")
    parser.add_argument("--input", required=True, help="图片或 MP4 路径")
    parser.add_argument("--output", required=True, help="输出 MP4 路径")
    parser.add_argument("--camera", default="push_in", help="推近/拉远/平移/旋转/轻晃/不运镜，或英文代码")
    parser.add_argument("--duration", type=float, default=DEFAULT_DURATION, help="输出时长（秒），默认 5")
    args = parser.parse_args()

    source = Path(args.input).expanduser().resolve()
    output = Path(args.output).expanduser().resolve()
    if not source.is_file():
        print(f"ERROR: input not found: {source}", file=sys.stderr)
        return 2
    camera = CAMERA_ALIASES.get(args.camera.strip().lower()) or CAMERA_ALIASES.get(args.camera.strip())
    if not camera:
        print(f"ERROR: unsupported camera: {args.camera}", file=sys.stderr)
        return 2
    if not 1.0 <= args.duration <= 30.0:
        print("ERROR: duration must be between 1 and 30 seconds", file=sys.stderr)
        return 2
    output.parent.mkdir(parents=True, exist_ok=True)
    ffmpeg = ffmpeg_exe()
    try:
        try:
            Image.open(source).verify()
            is_image = True
        except Exception:
            is_image = False
        if is_image:
            write_image_frames(ffmpeg, source, output, camera, args.duration)
        else:
            write_video_frames(ffmpeg, source, output, camera, args.duration)
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    print(f"OK: {output} camera={camera} duration={args.duration:g}s local_cost=0_video_credits")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
