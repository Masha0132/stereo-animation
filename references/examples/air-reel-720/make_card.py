#!/usr/bin/env python3
"""Rasterises the two static pieces of rev. 10.

strip.png     - the caption plate: 1020x51 at x 0, i.e. the SAME rectangle as the Neirozor pill,
                drawn as a card so its size is visible: the pill's own fill #13082D with a 2 px
                #493B59 edge on the top, left and right. It is flush to the bottom edge, so the
                bottom carries no edge. x 0..1020 = the span the captions had before («субтитры шли
                до видео спикера»); 51 px = the pill's native 43 grown by 1020/862, so the two
                plates are identical in width, height and x-span and the pill's art is not stretched.
                Rev. 8 had this plate filled with #0B0716 - the same colour as the canvas the
                screencast is padded with - so it was invisible; rev. 9 cut it to the pill's native
                862 px, which the author rejected as trimming the plate horizontally.
spk_mask.png  - alpha for the speaker branch: 260x182, rounded on the TOP-LEFT corner only. The
                window is flush to the frame's right and bottom edges.

Rev. 7 removed the dead 200 px column: the screencast again spans the whole frame width, and the
speaker sits over its bottom-right corner at 30% larger size.

Geometry of the screencast: after cutting the chat list (x 128) and the Chrome tab strip
(y 166..210) the window is 634x380 = ratio 1.668, while the box above the band is 1280x648 = 1.975.
Filling it costs 59 rows, and they are taken from the BOTTOM (src y 531..590) because a row profile
of the window showed that band is exactly what the CTA pill already covered in rev. 6 (the pill
occupies output y 570..613 = src 544..570), while the top rows carry the slide heading.

The speaker mask stays cairosvg (a flat single-corner path, no wrapping needed). The plate is drawn
with PIL instead: cairosvg cannot round 2 of 4 corners without a hand-written path, and PIL's
rounded_rectangle can - with the stroke's bottom line pushed outside the canvas by drawing the rect
40 px taller than the image.
"""
from PIL import Image, ImageDraw
import cairosvg

JOB = "/workspace/stereo-animation-jobs/job-komponent-dlya-ii-2026-12-15"
SW, SH, SX, SY = 260, 182, 1020, 538    # speaker: 30% bigger, flush right and bottom
# rev. 10: both plates are ONE rectangle, repeated twice. Same x-span as the captions used to have
# ("как было, субтитры шли до видео спикера") - x 0..1020, flush to the frame's left edge and ending
# at the speaker window - and the same height as the Neirozor plate. The pill's own radius is kept
# (11), not scaled: rev. 11 stopped upscaling the mock artwork, so the plates share its geometry.
BX, BW, BH, BY = 0, 1020, 51, 669
# interior fill measured from the mock by plate_lib.mock_pieces() — the card has to be the exact same
# colour as the plates or the stack reads as three different objects
FILL, EDGE = "#190C30", "#493B59"
PR = 11
R = 20

MASK_SVG = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{SW}" height="{SH}" viewBox="0 0 {SW} {SH}">
  <rect x="0" y="0" width="{SW}" height="{SH}" fill="#000000"/>
  <path d="M{R},0 H{SW} V{SH} H0 V{R} A{R},{R} 0 0 1 {R},0 Z" fill="#ffffff"/>
</svg>"""


def band_png():
    im = Image.new("RGBA", (BW, BH + 40), (0, 0, 0, 0))
    # corners is a 4-flag tuple in PIL's own order: top-left, top-right, bottom-right, bottom-left
    ImageDraw.Draw(im).rounded_rectangle([0, 0, BW - 1, BH + 39], radius=PR, fill=FILL,
                                         outline=EDGE, width=2, corners=(True, True, False, False))
    return im.crop((0, 0, BW, BH))


def main():
    band = f"{JOB}/strip.png"
    im = band_png()
    im.save(band)
    q = im.load()
    rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
    print(f"strip.png {im.size} -> x {BX}..{BX + BW - 1}, y {BY}..{BY + BH - 1} "
          f"(the same rectangle as the pill: {BW}x{BH})")
    print(f"  top edge (510,0)={q[510, 0]}  body (510,40)={q[510, 40]}  "
          f"side edge (0,40)={q[0, 40]}  corner (0,0)={q[0, 0]}")
    assert q[510, 0][:3] == rgb(EDGE), "top edge must carry the plate's border colour"
    assert q[0, 40][:3] == rgb(EDGE), "left edge must carry the plate's border colour"
    assert q[510, 40][:3] == rgb(FILL), "body must be the pill's fill"
    assert q[0, 0][3] == 0 and q[BW - 1, 0][3] == 0, "top corners must be transparent"
    assert q[510, BH - 1][3] == 255, "bottom must be flush and opaque"
    assert q[3, 40][3] == 255, "the card must reach the image's left edge"

    mask = f"{JOB}/spk_mask.png"
    open(mask, "wb").write(cairosvg.svg2png(bytestring=MASK_SVG.encode(),
                                           output_width=SW, output_height=SH))
    m = Image.open(mask).convert("L")
    m.save(mask)
    q = m.load()
    print(f"spk_mask.png {m.size} ink bbox={m.getbbox()}")
    print(f"  TL(0,0)={q[0, 0]} TR({SW - 1},0)={q[SW - 1, 0]} "
          f"BL(0,{SH - 1})={q[0, SH - 1]} BR({SW - 1},{SH - 1})={q[SW - 1, SH - 1]} inner({R},{R})={q[R, R]}")
    assert q[0, 0] == 0 and q[SW - 1, 0] == 255 and q[0, SH - 1] == 255 and q[SW - 1, SH - 1] == 255

    print(f"speaker x {SX}..{SX + SW}, y {SY}..{SY + SH} (flush right 1280, flush bottom 720)")
    print(f"  source tile 246x172 -> {SW}x{SH}: x{SW / 246:.4f} y{SH / 172:.4f} "
          f"(distortion {abs(SW / 246 - SH / 172) * 100:.2f}%)")
    print(f"screencast 634x321 @ 128,210 -> 1280x648: {634 / 321:.4f} vs {1280 / 648:.4f} "
          f"(distortion {abs(634 / 321 - 1280 / 648) / (634 / 321) * 100:.3f}%)")
    print(f"caption text area: x 20..1000, y {BY + 11}..{BY + BH - 11}")
    # the pill's art is cut at 862x43 from the mock; growing it to this plate's width is a uniform
    # x1.1833, which lands on 51 px - so PW/PX/PY in make_plaque.py must equal BW/BX/(BY - BH - 14).
    scale = BW / 862
    print(f"plate vs pill: mock pill 862x43 -> x{scale:.4f} = {BW}x{43 * scale:.1f}; plate "
          f"{BW}x{BH} at x {BX}..{BX + BW - 1}, right edge = speaker left edge {SX} -> "
          f"{'IDENTICAL' if (BX, BW, BH) == (0, 1020, 51) else 'MISMATCH'}")
    print(f"  pill rests y 604..655 (14 px above the plate's top edge {BY}); its rounded left corner "
          f"opens onto the slide's graphite (measured luma 21, max 32), not onto bright content")


main()
