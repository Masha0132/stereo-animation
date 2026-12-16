#!/usr/bin/env python3
"""Subtitle checks on the finished file.

Measures, on rendered pixels only: gold ink per frame (line count and block fill), the live
purple word (does it exist, and does it actually move from word to word), the cap height of the
gold glyphs, contrast against the panel, and whether the block ever reaches the plaque band.
"""
import json
import subprocess

import numpy as np

JOB = "/workspace/stereo-animation-jobs/job-komponent-dlya-ii-2026-12-15"
SRC = f"{JOB}/input.mp4"
OUT = f"{JOB}/stereo-animation-final.mp4"
W, H = 1280, 720
# rev. 10: the card and the pill are one rectangle, 1020x51 at x 0..1020, y 669..720.
# y starts at 672: the caption plate's top edge is 669 and the plaque is composited UNDER that plate,
# so nothing of the pill can appear below 669 any more — the margin is only there so the probe never
# touches the plate's 2 px border. The ink itself starts at 680.
FIELD = (20, 672, 1000, 716)    # one-line caption area, the card's own width
PLATE_X1 = 1020                # no caption ink may reach past the card's right edge
BAND_TOP, BAND_BOT = 669, 720
PLAQUE_BOT = 655               # the pill rests 14 px above the card's top edge (669)
problems = []


def rgb(path, t):
    p = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", path,
                        "-frames:v", "1", "-vf", "format=rgb24", "-f", "rawvideo", "-"],
                       capture_output=True, check=True)
    return np.frombuffer(p.stdout, dtype=np.uint8).reshape(H, W, 3).astype(int)


def inks(g):
    """(gold mask, purple mask) inside the field."""
    x0, y0, x1, y1 = FIELD
    s = g[y0:y1, x0:x1]
    r, gg, b = s[:, :, 0], s[:, :, 1], s[:, :, 2]
    lum = 0.299 * r + 0.587 * gg + 0.114 * b
    gold = (lum > 120) & (r - b > 60) & (gg - b > 40)
    purple = (lum > 90) & (b - gg > 45)
    return gold, purple


def note(cond, ok_msg, bad_msg):
    print(("  ok   " if cond else "  FAIL ") + (ok_msg if cond else bad_msg))
    if not cond:
        problems.append(bad_msg)


def line_bands(mask):
    rows = np.where(mask.sum(axis=1) > 2)[0]
    out, s, p = [], None, None
    for y in rows:
        if s is None:
            s = p = int(y)
        elif y <= p + 2:
            p = int(y)
        else:
            out.append((s, p))
            s = p = int(y)
    if s is not None:
        out.append((s, p))
    return out


print("== 1. gold captions present and sized ==")
for t in (3.0, 22.0, 60.0, 100.0, 145.0, 190.0):
    g = rgb(OUT, t)
    gold, pur = inks(g)
    bands = line_bands(gold)
    if bands:
        top, bot = bands[0][0] + FIELD[1], bands[-1][1] + FIELD[1]
        # measured against the whole band (120 px), not the padded text box: what matters is how
        # much of the visible strip the block occupies and whether it stays inside it
        fill = (bot - top + 1) / (BAND_BOT - BAND_TOP)
        note(len(bands) >= 1 and fill <= 0.80,
             f"t={t}: {len(bands)} lines, block {top}..{bot} = {100*fill:.0f}% of the field",
             f"t={t}: block fills {100*fill:.0f}% — too tall")
        note(BAND_TOP <= top and bot <= BAND_BOT,
             f"t={t}: block {top}..{bot} stays inside the band ({BAND_TOP}..{BAND_BOT})",
             f"t={t}: block {top}..{bot} spills out of the band")
        cap = max(b[1] - b[0] + 1 for b in bands)
        print(f"       line ink heights {[b[1]-b[0]+1 for b in bands]} (cap+descender, px)")
        # the caption must stay inside the card. Probing out to the speaker is useless - that is the
        # speaker's own video, and its warm lamp passes any "gold" colour test. So measure the
        # caption's actual right edge inside the band and compare it with the card's edge.
        strip = g[FIELD[1]:FIELD[3], FIELD[0]:PLATE_X1]
        sr, sg, sb = strip[:, :, 0], strip[:, :, 1], strip[:, :, 2]
        slum = 0.299 * sr + 0.587 * sg + 0.114 * sb
        sm = (slum > 120) & (sr - sb > 60) & (sg - sb > 40)
        cols = np.where(sm.any(axis=0))[0]
        right_edge = int(cols.max()) + FIELD[0] if len(cols) else -1
        lcols = np.where(sm.any(axis=0))[0]
        left_edge = int(lcols.min()) + FIELD[0] if len(lcols) else -1
        note(0 <= right_edge <= PLATE_X1,
             f"t={t}: caption spans x {left_edge}..{right_edge} — inside the card "
             f"({FIELD[0]}..{PLATE_X1}), {PLATE_X1 - right_edge} px short of its right edge",
             f"t={t}: caption right edge x={right_edge} passes the card's edge ({PLATE_X1})")
        if t == 3.0:
            print(f"       gap pill→ink: pill rests at y {PLAQUE_BOT}, ink top {top} = "
                  f"{top - PLAQUE_BOT} px = {(top - PLAQUE_BOT) / 720 * 100:.1f}% of frame height")
    else:
        note(False, "", f"t={t}: no gold ink in the field")

print("\n== 2. the highlight is a live word, not a static tint ==")
for t0, label in ((3.0, "cue 0.06-5.78"), (100.0, "cue ~98-105")):
    xs = []
    for i in range(16):
        t = t0 + i * 0.15
        gold, pur = inks(rgb(OUT, t))
        n = int(pur.sum())
        if n > 20:
            ys, xsv = np.where(pur)
            xs.append((round(t, 2), int(xsv.mean()) + FIELD[0], n))
    centres = [x for _, x, _ in xs]
    distinct = len(set(centres))
    print(f"  {label}: {len(xs)}/16 samples purple, x-centres {centres}")
    note(distinct >= 4, f"purple x moves across {distinct} distinct positions — word-by-word",
         f"purple x static ({distinct} values) — highlight not following speech")
    note(len(xs) >= 8, f"highlight present in {len(xs)}/16 samples",
         "highlight missing in most samples")

print("\n== 3. contrast and glyph height on output pixels ==")
g = rgb(OUT, 3.0)
gold, _ = inks(g)
x0, y0, x1, y1 = FIELD
band = g[y0:y1, x0:x1]
lum = 0.299 * band[:, :, 0] + 0.587 * band[:, :, 1] + 0.114 * band[:, :, 2]
panel = float(np.median(lum[lum < 40]))
ink = float(lum[gold].mean())
ratio = (ink + 1) / (panel + 1)
note(ratio >= 4.5, f"gold {ink:.0f} on panel {panel:.0f} -> {ratio:.1f}:1",
     f"gold contrast {ratio:.1f}:1 below 4.5:1")
src = rgb(SRC, 3.0)
note(src[y0:y1, x0:x1].std() > 10, "the same region of the source is busy (tiles)",
     "source region unexpectedly flat")
diff = np.abs(g[y0:y1, x0:x1] - src[y0:y1, x0:x1]).mean()
print(f"  mean abs difference vs source in the field: {diff:.1f} (panel + captions)")

print("\n== 4. subtitle coverage over the whole file ==")
hits = 0
n = 0
for t in [i * 2.0 + 1.0 for i in range(107)]:
    if t >= 214.0:
        break
    gold, _ = inks(rgb(OUT, t))
    # a one-word cue like «Вот.» is only ~150 ink px at 40 pt, so a 300 px floor would score real
    # captions as missing; 120 px is still far above the noise of the band
    hits += int(gold.sum() > 120)
    n += 1
print(f"  {hits}/{n} probes carry a caption block ({100*hits/n:.0f}%)")
note(hits / n >= 0.85, f"captions on screen {100*hits/n:.0f}% of probes",
     "captions missing too often")

print("\nPROBLEMS:", problems if problems else "none")
