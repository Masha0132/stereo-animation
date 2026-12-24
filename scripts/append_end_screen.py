#!/usr/bin/env python3
"""Append the approved horizontal end-screen with a short crossfade.

The original audio stream is copied unchanged. The final hold has no new audio.
"""

import argparse
import json
import subprocess
from fractions import Fraction
from pathlib import Path


SKILL_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_IMAGE = SKILL_ROOT / "assets/end-screen/horizontal-social.png"


def probe(path: Path) -> dict:
    result = subprocess.run(
        [
            "ffprobe", "-v", "error", "-show_entries",
            "stream=codec_type,width,height,avg_frame_rate,nb_frames,duration",
            "-of", "json", str(path),
        ],
        check=True, capture_output=True, text=True,
    )
    return json.loads(result.stdout)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="approved horizontal MP4 before end screen")
    parser.add_argument("output", type=Path, help="new MP4 path")
    parser.add_argument("--image", type=Path, default=DEFAULT_IMAGE)
    args = parser.parse_args()

    source = args.input.resolve()
    output = args.output.resolve()
    image = args.image.resolve()
    if not source.is_file() or not image.is_file():
        parser.error("input video and end-screen image must exist")
    if source == output or output.exists():
        parser.error("output must be a new file; do not overwrite the source or an existing result")

    streams = probe(source)["streams"]
    video = next((s for s in streams if s["codec_type"] == "video"), None)
    if video is None:
        parser.error("input has no video stream")
    width, height = int(video["width"]), int(video["height"])
    if width <= height:
        parser.error("the approved end-screen is only for horizontal video")
    fps = Fraction(video["avg_frame_rate"])
    if fps <= 0:
        parser.error("could not determine video frame rate")
    frame_count = int(video.get("nb_frames") or round(float(video["duration"]) * float(fps)))
    if frame_count < 1:
        parser.error("could not determine video frame count")

    transition_frames = max(1, round(0.5 * float(fps)))
    hold_frames = max(1, round(7.0 * float(fps)))
    transition = float(Fraction(transition_frames, 1) / fps)
    hold = float(Fraction(hold_frames, 1) / fps)
    source_duration = float(Fraction(frame_count, 1) / fps)
    total_frames = frame_count + transition_frames + hold_frames
    fps_text = f"{fps.numerator}/{fps.denominator}"

    filters = (
        f"[0:v]fps={fps_text},settb=AVTB,format=yuv420p,"
        f"tpad=stop_mode=clone:stop_duration={transition:.6f}[main];"
        f"[1:v]fps={fps_text},scale={width}:{height}:"
        f"force_original_aspect_ratio=increase,crop={width}:{height},"
        f"format=yuv420p,settb=AVTB[card];"
        f"[main][card]xfade=transition=fade:duration={transition:.6f}:"
        f"offset={source_duration:.6f},format=yuv420p[v]"
    )
    output.parent.mkdir(parents=True, exist_ok=True)
    command = [
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-n",
        "-i", str(source), "-loop", "1", "-framerate", fps_text,
        "-t", f"{transition + hold:.6f}", "-i", str(image),
        "-filter_complex", filters, "-map", "[v]", "-map", "0:a:0?",
        "-c:v", "libx264", "-preset", "fast", "-crf", "18",
        "-pix_fmt", "yuv420p", "-r", fps_text, "-frames:v", str(total_frames),
        "-color_primaries", "bt709", "-color_trc", "bt709",
        "-colorspace", "bt709", "-c:a", "copy", "-movflags", "+faststart",
        str(output),
    ]
    subprocess.run(command, check=True)
    print(f"{output} — {transition:.3f}s transition + {hold:.3f}s full end-screen hold")


if __name__ == "__main__":
    main()
