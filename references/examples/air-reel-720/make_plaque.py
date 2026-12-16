#!/usr/bin/env python3
r"""
Builds the «Нейрозор» CTA plaque for this 1280x720 video: cuts it out of the author's mockup
untouched, then renders its two appearances as RGBA frame sequences.

Same gesture as the accepted 1920x1080 version (rev. 13 of layout_16x9_2026-11-30_13-38-00),
carried over at x0.6667 (862/1294): rise from the bottom edge -> press x1.030 -> release ->
hop 1 -> 1.2 s beat -> hop 2 -> long still pause to read -> leave. Nothing about the artwork is
redrawn; every frame is the same master bitmap scaled, shifted and faded, computed in a 2x
supersampled canvas and area-averaged back down so the motion is subpixel.

The mockup is 1280x721 for a 1280x720 target. Its pill is 862x43 in x 15..877, y 662..705; rev. 10
grows that cut uniformly by 1020/862 = x1.1833 so the plaque and the caption plate become the same
rectangle (1020x51, x 0..1020, ending at the speaker window) instead of the pill being 862 wide and
the captions 1020. The artwork itself is still not redrawn - one resample, then scale/shift/fade.

usage: make_plaque.py
"""
import json
import os
import shutil

import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plate_lib import purple_plate

from PIL import Image, ImageDraw

MAKET = "/root/workspace/photo_2026-12-11_17-08-39.jpg"   # 1280x721 -> 1:1 for this video
JOB = "/workspace/stereo-animation-jobs/job-komponent-dlya-ii-2026-12-15"
MASTER = f"{JOB}/plaque_master.png"
MANIFEST = f"{JOB}/plaque_manifest.json"
FPS = 30

NATIVE = (15, 662, 877, 705)     # measured border-to-border, #BE96FF traced row by row
NATIVE_R = 11.0
SS = 2                            # the animator works in a 2x canvas

# rest geometry on the 1280x720 frame. Rev. 10: the pill and the caption plate are ONE rectangle
# repeated twice - both x 0..1020 (flush left, ending at the speaker window, which is how far the
# captions used to run) and both 51 px tall. The pill's art is cut at 862x43 from the mock, so
# growing it to 1020 wide is a uniform x1.1833 -> 50.9 = 51 px. Nothing is stretched out of
# proportion; the headline just gets bigger (cap 15 -> 17.7 px).
# PY 604 puts its rest bottom at 655, 14 px above the plate's top edge (669) and 25 px (3.5 %) above
# the caption ink (top y 680) — the spacing rev. 9/10 were accepted with. The entry/exit slide goes
# 36 px down, but the plate is composited OVER the plaque, so that part is hidden behind the plate
# rather than sitting on the text: the pill is never in front of a caption.
PW, PH, PX, PY = 1020, 51, 0, 604

# canvas that holds the moving plaque. Rev. 10b: y 580..700. The pill starts the entry at 640..691,
# i.e. 22 px of it are behind the caption plate, and it ends the exit the same way - that occlusion
# is the reveal. Its left edge is x 0, so the press peak (x1.030 -> 1050 wide, x -15..1035) is cut
# at x 0, exactly where the frame cuts it anyway.
CW, CH, OX, OY = 1040, 120, 0, 580
CX = (PX + PW / 2 - OX) * SS
CY = (PY + PH / 2 - OY) * SS

# --- timeline, seconds from the appearance start (durations are resolution-independent) ------
IN_D, PRESS_D, REL_D, JUMP_D, BEAT_D, OUT_D = 0.55, 0.30, 0.30, 0.84, 1.20, 0.50
K = PW / 1294.0                   # travel distances scale with the plaque, not with the frame
# Rev. 10b: the plaque is now composited UNDER the caption plate, so the plate hides the part of the
# pill that dips below y 669 - the pill genuinely rises out from behind it again, which is the
# gesture that went invisible when both plates became the same colour and size. RISE back to the
# accepted 16x9 proportion (46 px on a 64 px pill = 0.72 of its height -> 36 px on 51 px).
RISE, PRESS_TO = 36.0, 1.030
HOPS = [(20.0 * K, 6.0 * K), (16.0 * K, 5.0 * K)]
HOP_UP, HOP_FALL, HOP_RB = 0.30, 0.26, 0.14
FADE_IN, FADE_OUT = 0.38, 0.42

# two appearances, both on a line about the SITE (the author's call on 2026-12-16: «плашки нейрозора
# должны всплывать в подходящие моменты когда спикер говорит про сайт», chosen: 45.2 and 117.8)
APPEARANCES = [
    ("ap1", 45.20, 60.20,
     "«Вот он сделал сайт.» — первый момент, когда результат уже на экране"),
    ("ap2", 117.76, 132.76,
     "«этот сайт выложи по такому-то адресу, ну там стереосэм точка ру слэш септики» — адрес нашего сервиса"),
]

ease_out = lambda u: 1 - (1 - u) ** 3
ease_in = lambda u: u * u
ease_io = lambda u: 3 * u * u - 2 * u * u * u


def build_master():
    """The plate at SS x supersampling, built by plate_lib: the mock's pill content at NATIVE scale
    on the left and the «наш сервис / STEREOSAM.RU» note in the freed right column. No upscale of the
    artwork, so the headline keeps its 15 px cap and its 9:1 contrast."""
    plate = purple_plate()[0]
    big = plate.resize((PW * SS, PH * SS), Image.BOX)
    big.save(MASTER)
    return big


def hop(j, lift, rebound):
    """one hop: up, gravity fall, small rebound, settle. j from the hop's start."""
    rest = JUMP_D - HOP_UP - HOP_FALL - HOP_RB
    if j < HOP_UP:
        return -lift * ease_out(j / HOP_UP)
    if j < HOP_UP + HOP_FALL:
        return -lift * (1 - ease_in((j - HOP_UP) / HOP_FALL))
    if j < HOP_UP + HOP_FALL + HOP_RB:
        return -rebound * ease_out((j - HOP_UP - HOP_FALL) / HOP_RB)
    return -rebound * (1 - ease_in((j - HOP_UP - HOP_FALL - HOP_RB) / rest))


def state(t, dur):
    out_at = dur - OUT_D
    hop1 = IN_D + PRESS_D + REL_D
    beat = hop1 + JUMP_D
    hop2 = beat + BEAT_D
    read = hop2 + JUMP_D
    if t < IN_D:
        e = ease_out(t / IN_D)
        a = ease_out(min(1.0, t / FADE_IN))
        return 0.955 + 0.045 * e, RISE * (1 - e), a
    if t < IN_D + PRESS_D:
        return 1 + (PRESS_TO - 1) * ease_io((t - IN_D) / PRESS_D), 0.0, 1.0
    if t < hop1:
        u = (t - IN_D - PRESS_D) / REL_D
        return PRESS_TO - (PRESS_TO - 1) * ease_out(u), 0.0, 1.0
    if t < beat:
        dy = hop(t - hop1, *HOPS[0])
        return 1 + 0.012 * (-dy / HOPS[0][0]), dy, 1.0
    if t < hop2:
        return 1.0, 0.0, 1.0
    if t < read:
        dy = hop(t - hop2, *HOPS[1])
        return 1 + 0.012 * (-dy / HOPS[1][0]), dy, 1.0
    if t < out_at:
        return 1.0, 0.0, 1.0
    u = min(1.0, (t - out_at) / OUT_D)
    e = ease_in(u)
    return 1 - 0.025 * e, RISE * e, (1 - u) ** 1.6


def main():
    master = build_master()
    mw, mh = master.size
    print(f"master {mw}x{mh} (={PW}x{PH} at x{SS}) -> rest x {PX}..{PX+PW}, y {PY}..{PY+PH}")
    print(f"canvas {CW}x{CH} @ {OX},{OY}; press peak width {PW*PRESS_TO:.0f} -> "
          f"x {PX+PW/2-PW*PRESS_TO/2:.0f}..{PX+PW/2+PW*PRESS_TO/2:.0f}")
    # the invariants this layout is built on. INK_TOP is the first gold row of the caption, measured
    # on the rendered file by verify_subs.py; the plate's top edge is its BY in make_card.py.
    INK_TOP, PLATE_TOP = 680, 669
    dip = PY + PH + RISE                       # lowest point of the entry/exit slide
    hop_top = PY - max(l for l, _ in HOPS) - 1  # highest point, rounded up by the hop stretch
    print(f"pill: rest bottom {PY+PH} (plate top {PLATE_TOP}), lowest dip {dip}, highest hop "
          f"{hop_top}; gap rest->ink {INK_TOP-(PY+PH)} px = {(INK_TOP-(PY+PH))/720*100:.1f}% of height")
    assert PY + PH <= PLATE_TOP, f"pill must stay above the plate's edge, got {PY+PH}"
    assert PLATE_TOP < dip < PLATE_TOP + PH, \
        f"the plate must cover part but not all of the dipped pill (dip {dip}, plate {PLATE_TOP})"
    assert OY <= hop_top and OY + CH >= dip + 1, "canvas must contain the whole trajectory"
    # the two plates must be the same rectangle; check it against the rendered card, not a comment
    card = Image.open(f"{JOB}/strip.png")
    assert card.size == (PW, PH) and PX == 0, \
        f"plate is {card.size} at x 0, pill is {(PW, PH)} at x {PX} — they must be identical"
    assert PW + PX <= 1020, "both plates end at the speaker window (x 1020)"
    entries, total = [], 0
    for name, start, end, why in APPEARANCES:
        d = os.path.join(JOB, "plaque", name)
        shutil.rmtree(d, ignore_errors=True)
        os.makedirs(d, exist_ok=True)
        dur = end - start
        n = int(round(dur * FPS)) + 1
        for i in range(n):
            s, dy, a = state(i / FPS, dur)
            w, h = round(mw * s), round(mh * s)
            img = master.resize((w, h), Image.BOX)
            if a < 0.999:
                r, g, b, al = img.split()
                img = Image.merge("RGBA", (r, g, b, al.point(lambda v: int(v * a))))
            canvas = Image.new("RGBA", (CW * SS, CH * SS), (0, 0, 0, 0))
            canvas.paste(img, (round(CX - w / 2), round(CY + dy * SS - h / 2)))
            canvas.resize((CW, CH), Image.BOX).save(f"{d}/f_{i:04d}.png")
        total += n
        entries.append({"dir": f"{d}/f_%04d.png", "start": round(start, 3),
                        "end": round(end, 3), "frames": n, "why": why})
        read = dur - (IN_D + PRESS_D + REL_D + JUMP_D + BEAT_D + JUMP_D) - OUT_D
        print(f"{name}: {start:.2f}-{end:.2f} ({dur:.2f}s) read-pause={read:.2f}s frames={n}")

    timeline = {
        "press_peak": IN_D + PRESS_D,
        "hop1_apex": IN_D + PRESS_D + REL_D + HOP_UP,
        "beat_from": IN_D + PRESS_D + REL_D + JUMP_D,
        "hop2_apex": IN_D + PRESS_D + REL_D + JUMP_D + BEAT_D + HOP_UP,
        "read_from": IN_D + PRESS_D + REL_D + JUMP_D + BEAT_D + JUMP_D,
        "out": OUT_D,
    }
    json.dump({"canvas": [CW, CH, OX, OY], "fps": FPS, "timeline": timeline,
               "rest": [PX, PY, PW, PH], "appearances": entries},
              open(MANIFEST, "w"), ensure_ascii=False, indent=1)
    print(f"total frames={total}  manifest={MANIFEST}")


if __name__ == "__main__":
    main()
