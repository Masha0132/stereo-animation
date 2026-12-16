#!/usr/bin/env python3
r"""Builds the two CTA plates at 1020x51: the «Нейрозор» one and the blue «STEREO Keywords» one.

WHY THIS FILE EXISTS. The mock's pill is 862x43 and its interior is packed — the widest free gap
inside it is 13 px (measured column by column), so a "this is our service" note cannot be placed
inside the artwork. Rev. 10 got the plate to 1020 by upscaling the whole pill x1.1833, which both
softened the headline (contrast 9.1 -> 7.7:1) and left no room for a mark. Here the artwork stays at
NATIVE scale and is pasted into a plate drawn in the mock's own style, so the ~160 px that the
upscale used to burn on stretching become the brand zone instead.

The plate is drawn, not photographed: rounded rect, the mock's own fill and border colours sampled at
runtime from the interior, a separator identical to the mock's own "|" separators, then the mark.

usage: plate_lib.py            # writes previews and prints the measured numbers
"""
from PIL import Image, ImageDraw, ImageFont

MOCK = "/root/workspace/photo_2026-12-11_17-08-39.jpg"
JOB = "/workspace/stereo-animation-jobs/job-komponent-dlya-ii-2026-12-15"
FONT_DIR = "/usr/share/fonts/truetype/manrope/"

PW, PH, R = 1020, 51, 11
NATIVE = (15, 662, 877, 705)                       # pill border-to-border in the mock
# interior only: 12 px in from the left (past the r=11 cap curve), 3 px past each border row
CONTENT = (NATIVE[0] + 12, NATIVE[1] + 3, NATIVE[2] - 3, NATIVE[5 - 2] - 3)

PURPLE = {"border": "#BE96FF", "sep": "#5B4A7E", "ink": "#E4DAFB", "chip": "#FDD400",
          "chip_ink": "#171029"}
BLUE = {"border": "#7FBFFF", "sep": "#2F5C8C", "ink": "#D6E8FF", "chip": "#FDD400",
        "chip_ink": "#0A1226", "fill": "#0A1230"}


def font(size, weight="manrope-extrabold.ttf"):
    return ImageFont.truetype(FONT_DIR + weight, size)


def tw(f, s):
    b = f.getbbox(s)
    return b[2] - b[0]


def th(f, s):
    b = f.getbbox(s)
    return b[3] - b[1]


def mock_pieces():
    """(interior RGBA crop, measured fill rgb, measured headline ink rgb)."""
    im = Image.open(MOCK).convert("RGB")
    crop = im.crop(CONTENT)
    px = list(crop.getdata())
    # the fill is the MOST COMMON colour, not the average — averaging pulls in the glyph pixels
    fill = tuple(int(sorted(p[i] for p in px)[len(px) // 2]) for i in range(3))
    g = crop.convert("L")
    gp = g.load()
    cut = sorted(g.getdata(), reverse=True)[max(0, len(px) // 60)]   # glyph cores only
    ink_px = [px[y * crop.width + x] for y in range(crop.height) for x in range(crop.width)
              if gp[x, y] >= cut]
    ir = tuple(round(sum(p[i] for p in ink_px) / len(ink_px)) for i in range(3))
    return crop.convert("RGBA"), fill, ir


def plate_frame(d, w, h, fill, border, r=11, bw=2):
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=r, fill=fill, outline=border, width=bw)


def separator(d, x, cy, h, col):
    d.line([(x, cy - h // 2), (x, cy + h // 2)], fill=col, width=2)


def brand_mark(d, x, cy, pal, fill_luma):
    """The 'this is ours' note: two quiet lines, left aligned, in the plate's own ink colour."""
    f1, f2 = font(12, "manrope-semibold.ttf"), font(14)
    h1, h2 = th(f1, "наш сервис"), th(f2, "STEREOSAM.RU")
    gap = 5
    top = cy - (h1 + gap + h2) // 2
    d.text((x, top - f1.getbbox("наш сервис")[1]), "наш сервис", font=f1, fill=pal["sep"] if False else
           (pal["ink"][0], pal["ink"][1], pal["ink"][2], 165))
    d.text((x, top + h1 + gap - f2.getbbox("STEREOSAM.RU")[1]), "STEREOSAM.RU", font=f2,
           fill=pal["ink"][:3] + (255,) if len(pal["ink"]) == 3 else pal["ink"])
    return x + max(tw(f1, "наш сервис"), tw(f2, "STEREOSAM.RU"))


def purple_plate():
    """1020x51: the mock's pill content at native scale on the left, the brand mark on the right."""
    content, fill, ink = mock_pieces()
    im = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    plate_frame(d, PW, PH, fill + (255,), (190, 150, 255, 255), R)
    cy = PH // 2
    im.paste(content, (3, cy - content.height // 2), content)
    d = ImageDraw.Draw(im)
    assert 3 + content.width + 6 <= MARK_SEP, \
        f"artwork ends at {3 + content.width}, the mark column starts at {MARK_SEP}"
    separator(d, MARK_SEP, cy, 20, (91, 74, 126, 255))
    end = brand_mark(d, MARK_X, cy, {"ink": ink + (255,), "sep": (91, 74, 126, 255)}, None)
    return im, fill, ink, (MARK_SEP, end)


MARK_X = 870          # where the brand note starts — the same column in both plates
MARK_SEP = 859        # and its separator, taken from the purple plate's free zone


def blue_plate():
    """The same rectangle in blue, on the purple plate's grid: offer | chip | action || mark."""
    im = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    plate_frame(d, PW, PH, BLUE["fill"], (127, 191, 255, 255), R)
    cy = PH // 2
    ink = (214, 232, 255, 255)
    # kegs chosen so the three blocks fill x 16..MARK_SEP the same way the mock's own three blocks
    # fill the purple plate (its headline cap is ~15 px, i.e. a ~21 px font) — otherwise the blue
    # plate either drifts apart into wide gaps or ends with a hole before the mark column.
    f_h, f_c, f_a = font(23), font(21), font(20)
    head, chip, act = "Успейте вперёд конкурентов", "STEREO Keywords", "Ссылка в описании"
    hw, aw = tw(f_h, head), tw(f_a, act)
    cw, chh = tw(f_c, chip), th(f_c, chip)
    pad = 12
    boxw = cw + 2 * pad
    span = MARK_SEP - 16 - 14
    gap = (span - (hw + boxw + aw)) / 2
    assert 14 <= gap <= 60, f"blue plate gaps came out {gap:.0f} px — retune the kegs"
    x = 16
    d.text((x, cy - th(f_h, head) // 2 - f_h.getbbox(head)[1]), head, font=f_h, fill=ink)
    x += hw + gap
    separator(d, x - gap / 2, cy, 20, (47, 92, 140, 255))
    d.rounded_rectangle([x, cy - chh // 2 - pad // 2, x + boxw, cy + chh // 2 + pad // 2],
                        radius=8, fill=(253, 212, 0, 255))
    d.text((x + pad, cy - chh // 2 - f_c.getbbox(chip)[1]), chip, font=f_c, fill=(10, 18, 38, 255))
    x += boxw + gap
    separator(d, x - gap / 2, cy, 20, (47, 92, 140, 255))
    d.text((x, cy - th(f_a, act) // 2 - f_a.getbbox(act)[1]), act, font=f_a, fill=ink)
    separator(d, MARK_SEP, cy, 20, (47, 92, 140, 255))
    brand_mark(d, MARK_X, cy, {"ink": ink, "sep": (47, 92, 140, 255)}, None)
    print(f"blue: blocks span x 16..{x + aw}, gap {gap:.1f}, mark column at x {MARK_X}")
    return im


if __name__ == "__main__":
    pp, fill, ink, (sepx, markend) = purple_plate()
    pp.save(f"{JOB}/plate_purple.png")
    bp = blue_plate()
    bp.save(f"{JOB}/plate_blue.png")
    print(f"content crop {CONTENT} -> {Image.open(MOCK).crop(CONTENT).size} pasted at x 3")
    print(f"measured fill {fill}, measured headline ink {ink}")
    print(f"purple: separator x {sepx}, mark ends x {markend} (plate is {PW} wide, "
          f"border at {PW-2})")
    print(f"free right zone: {PW - 3 - (3 + Image.open(MOCK).crop(CONTENT).width)} px")
    for p, n in ((pp, "purple"), (bp, "blue")):
        bb = p.getbbox()
        print(f"{n}: bbox {bb}, opaque px {sum(1 for q in p.getdata() if q[3] > 200)}")
