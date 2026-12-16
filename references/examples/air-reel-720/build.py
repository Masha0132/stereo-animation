#!/usr/bin/env python3
r"""
Full composition in ONE encode: chat sidebar cut off the screencast, one-line captions, a small
speaker window flush to the bottom-right corner, the Neirozor plaque, and the STEREO Keywords
announcement (full-screen popup -> thin blue plate).

Why one pass: the earlier chain was render.py (panel) -> ass -> plaque, i.e. three encodes of the
same 720p frames. Here the layout is a re-composition of the footage, which render.py is not
allowed to do (SKILL.md rules 1 and 4: same frame, no new canvas), so it is built the way the
accepted 1920x1080 cut was - one filter graph, audio stream-copied.

Measured geometry (constant over all 71 probes of the timeline):
  window content      x 12..760, y 165..589; the chat/sidebar column ends at x 128 (a 187-unit
                      brightness step at t=20 and t=100), and the top 44 rows (y 166..210) are the
                      Chrome tab strip and address bar. Cutting both leaves 634x380 @ 128,210.
  screencast          crop 634x321 @ 128,210 -> 1280x648. 634x380 is ratio 1.668 against the box's
                      1.975, so 59 rows are given up from the BOTTOM (src y 531..590) - a row profile
                      showed that band is what the plates already cover, while the top rows carry the
                      slide heading. Distortion 0.012 %.
  speaker tile        x 1022..1268, y 10..182 -> crop 246x172 @ 1022,10 -> 260x182 @ 1020,538, flush
                      right and bottom, top-left corner rounded
  caption plate       1020x51 @ 0,669 - the same rectangle as both CTA plates: flush to the frame's
                      left edge, ending at the speaker window. Fill = the mock's measured interior
                      fill #190C30, 2 px #493B59 edge on three sides; text x 20..1000, y 677..705.
  plaque canvas       1040x120 @ 0,580, plate 1020x51 @ 0,604 (ap1 45.20..60.20, ap2 117.76..132.76)
  keywords popup      1280x648 @ 0,0, 145.80..151.60 — covers the screencast only; the speaker and
                      the subtitles are drawn after it, so both stay live
  keywords plate      1040x120 @ 0,580, 151.20..214.13 — what the popup collapses into

Layer order, bottom to top: screencast -> pad -> KEYWORDS POPUP -> NEIROZOR PLAQUES -> KEYWORDS
PLATE -> caption plate -> speaker -> subtitles. Both CTA plates are composited UNDER the caption
plate: they share its colour and rectangle, so sliding in front of it read as nothing (the author's
«куда пропала анимация плашки нейрозора»). Behind it, the plate's top edge clips them and the rise
becomes an emergence again, and the opaque plate guarantees neither can ever cover a caption.

The composite runs in yuv444p, not gbrp: 4:4:4 keeps the full-resolution alpha the rounded corners
need without taking luma through RGB twice.

usage: build.py [--no-plaque] [--crf N] [--preset P] [--clip START DUR]
"""
import argparse
import json
import os
import subprocess
import sys

JOB = "/workspace/stereo-animation-jobs/job-komponent-dlya-ii-2026-12-15"
SRC = f"{JOB}/input.mp4"
OUT = f"{JOB}/stereo-animation-final.mp4"
BAND = f"{JOB}/strip.png"
MASK = f"{JOB}/spk_mask.png"
ASS = f"{JOB}/subtitles.ass"
MANIFESTS = (f"{JOB}/plaque_manifest.json", f"{JOB}/keywords_manifest.json")

UP = "lanczos+accurate_rnd+full_chroma_inp+full_chroma_int"

ap = argparse.ArgumentParser()
ap.add_argument("--crf", default="10")
ap.add_argument("--preset", default="slow")
ap.add_argument("--no-plaque", action="store_true")
ap.add_argument("--clip", nargs=2, metavar=("START", "DUR"), default=None,
                help="render only this window to qtest/clip.mp4 — for smoke tests")
a = ap.parse_args()

out = f"{JOB}/qtest/clip.mp4" if a.clip else OUT

parts = [
    "[0:v]split=2[baseA][baseB]",
    f"[baseA]crop=634:321:128:210,deblock,scale=1280:648:flags={UP},"
    f"unsharp=5:5:1.0:5:5:0.0,format=yuv444p[sc]",
    f"[baseB]crop=246:172:1022:10,scale=260:182:flags={UP},unsharp=5:5:0.5:5:5:0.0,format=yuv444p[sp]",
    "[2:v]format=gray[spm]",
    "[sp][spm]alphamerge[spa]",
    "[sc]pad=1280:720:0:0:#0B0716[c0]",
]
label = "c0"

# every animated overlay is declared by a manifest; each entry carries its own canvas
overlays = []
if not a.no_plaque:
    for mf in MANIFESTS:
        if not os.path.exists(mf):
            sys.exit(f"missing {mf} — run make_plaque.py / make_keywords.py first")
        doc = json.load(open(mf, encoding="utf-8"))
        default = doc.get("canvas")
        for e in doc.get("appearances", doc.get("overlays", [])):
            overlays.append((e["start"], e["end"], e["dir"], e.get("canvas", default), doc["fps"]))
    overlays.sort(key=lambda o: o[0])

for n, (start, end, d, (cw, ch, ox, oy), fps) in enumerate(overlays):
    parts.append(f"[{3 + n}:v]format=yuva444p,setpts=PTS+{start:.3f}/TB[pl{n}]")
    src = label
    label = f"pb{n}"
    parts.append(f"[{src}][pl{n}]overlay={ox}:{oy}:format=auto:eof_action=pass:repeatlast=0:"
                 f"enable='between(t,{start:.3f},{end:.3f})'[{label}]")

parts += [
    "[1:v]format=yuva444p[st]",
    f"[{label}][st]overlay=0:669:format=auto[c1]",
    "[c1][spa]overlay=1020:538:format=auto[c2]",
    f"[c2]ass='{ASS}'[c3]",
    "[c3]format=yuv420p[v]",
]

cmd = ["ffmpeg", "-hide_banner", "-v", "error", "-y", "-i", SRC, "-i", BAND, "-i", MASK]
# the clip seek goes AFTER the inputs on purpose: an input-side -ss resets PTS to zero, and then the
# overlays' enable='between(t,…)' windows and the ASS timings no longer match the frames.
for _, _, d, _, fps in overlays:
    cmd += ["-framerate", str(fps), "-i", d]
if a.clip:
    cmd += ["-ss", str(a.clip[0]), "-t", str(a.clip[1])]
cmd += ["-filter_complex", ";".join(parts),
        "-map", "[v]", "-map", "0:a?", "-map_metadata", "0", "-map_chapters", "0",
        "-c:v", "libx264", "-preset", a.preset, "-crf", a.crf, "-pix_fmt", "yuv420p",
        "-c:a", "copy", "-movflags", "+faststart", "-max_muxing_queue_size", "4096", out]

graph = ";\n".join(parts)
open(f"{JOB}/build_graph.txt", "w", encoding="utf-8").write(graph)
print(f"{len(overlays)} animated overlays:",
      ", ".join(f"{o[2].split('/')[-2]} {o[0]:.2f}-{o[1]:.2f}" for o in overlays))
print("\nrunning ffmpeg …", flush=True)
r = subprocess.run(cmd)
if r.returncode:
    sys.exit(f"ffmpeg failed with {r.returncode}")
print("wrote", out)
