#!/usr/bin/env python3
r"""The STEREO Keywords announcement: a full-screen popup with confetti, then a thin blue plate.

Requested 2026-12-16: «добавим еще одну плашку там где спикер говорит про вордстат — нужно прям на
весь экран всплывающее окно с салютом и подпрыжкой с текстом ... потом эта плашка становится такой же
узкой как нейрозор ... только синий цвет вместо фиолетового».

Timings come from the transcript: the speaker introduces the Wordstat service at 145.80 («вот сервис
по ворстату я хочу сделать… заходишь в Telegram-бот, вводишь ключевик»), so the popup opens there.
It covers the SCREENCAST ONLY — the graph draws the speaker window and the subtitles after it, so
both stay live, which is the option the author picked.

  popup   1280x648 canvas @ 0,0   145.80 .. 151.60   drop-in -> press -> hop -> confetti -> collapse
  pill    1040x120 canvas @ 0,580 151.20 .. 214.13   the same rise/press/hop gesture as the plaque,
                                                      drawn under the caption plate so it emerges
                                                      from behind it, and it stays to the end.

usage: make_keywords.py
"""
import json
import math
import os
import random
import shutil
import sys

from PIL import Image, ImageDraw

JOB = "/workspace/stereo-animation-jobs/job-komponent-dlya-ii-2026-12-15"
sys.path.insert(0, JOB)
from plate_lib import blue_plate, font, tw, th, PW, PH  # noqa: E402

FPS = 30
SS = 2
POP_START, POP_END = 145.80, 151.60
PILL_START, PILL_END = 151.20, 214.13

# popup card, inset from the frame so it reads as a window rather than a colour wash
CX0, CY0, CX1, CY1 = 16, 16, 1264, 632
CW, CH = CX1 - CX0, CY1 - CY0
FILL = (10, 18, 48, 255)
BORDER = (127, 191, 255, 255)
GOLD = (255, 233, 74, 255)
WHITE = (226, 236, 250, 255)
MUTED = (120, 150, 195, 255)

# the pill's own gesture is reused from the plaque animator
from make_plaque import state  # noqa: E402

CONFETTI = [(255, 233, 74), (127, 191, 255), (190, 150, 255), (234, 234, 245)]
BURSTS = [(0.34, (0.30, 0.16)), (1.02, (0.72, 0.13)), (1.85, (0.50, 0.06))]

# Drawn fireworks («нарисованные салютики», asked for on 2026-12-16): spokes that shoot out, a dot at
# each tip and a faint ring, staggered so several are open at once. Placed only where the card has no
# text — top strip (headline starts at y 150), the two side columns and the bottom corners.
# (t0, fx, fy, r_max, n_spokes, palette)
FIREWORKS = [
    (0.28, 0.100, 0.125, 82, 14, (255, 233, 74)),
    (0.60, 0.900, 0.095, 90, 16, (127, 191, 255)),
    (1.05, 0.055, 0.700, 64, 12, (190, 150, 255)),
    (1.55, 0.945, 0.660, 72, 13, (255, 233, 74)),
    (2.05, 0.500, 0.052, 58, 12, (234, 234, 245)),
    (2.70, 0.150, 0.880, 70, 13, (127, 191, 255)),
    (3.30, 0.855, 0.885, 66, 12, (190, 150, 255)),
]
FW_LIFE = 1.45
fw_rng = random.Random(70712)
FW_JITTER = [[fw_rng.uniform(-0.09, 0.09) for _ in range(f[4])] for f in FIREWORKS]
rnd = random.Random(20261216)


def particles():
    out = []
    for t0, (fx, fy) in BURSTS:
        n = 46 if fx != 0.50 else 60
        for _ in range(n):
            ang = rnd.uniform(0, 2 * math.pi)
            spd = rnd.uniform(150, 560)
            out.append({
                "t0": t0, "x": fx * CW, "y": fy * CH,
                "vx": math.cos(ang) * spd, "vy": math.sin(ang) * spd - rnd.uniform(40, 220),
                "life": rnd.uniform(0.9, 1.9), "w": rnd.uniform(4, 11), "h": rnd.uniform(2, 5),
                "spin": rnd.uniform(-9, 9), "rot": rnd.uniform(0, 360),
                "col": rnd.choice(CONFETTI), "streak": rnd.random() < 0.3,
            })
    return out


PARTS = particles()


def card_base():
    im = Image.new("RGBA", (CW * SS, CH * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, CW * SS - 1, CH * SS - 1], radius=22 * SS, fill=FILL,
                        outline=BORDER, width=3 * SS)
    d.rounded_rectangle([6 * SS, 6 * SS, CW * SS - 7 * SS, CH * SS - 7 * SS], radius=17 * SS,
                        outline=(47, 92, 140, 255), width=SS)
    return im.resize((CW, CH), Image.BOX)


def card_text():
    im = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = CW // 2

    def line(s, size, col, y, weight="manrope-extrabold.ttf"):
        f = font(size, weight)
        b = f.getbbox(s)
        d.text((cx - tw(f, s) // 2, y - b[1]), s, font=f, fill=col)
        return tw(f, s)

    line("STEREO Keywords уже здесь!", 64, GOLD, 150)
    f = font(64)
    w = tw(f, "STEREO Keywords уже здесь!")
    d.line([(cx - w // 2 + 8, 236), (cx + w // 2 - 8, 236)], fill=(47, 92, 140, 255), width=3)
    line("Попробуйте наш новый сервис.", 36, WHITE, 280)
    line("Успейте вперёд конкурентов.", 36, WHITE, 332)
    line("Ссылка в описании!", 42, GOLD, 408)
    # the brand note, centred as one string so the separator cannot drift
    f1, f2 = font(17, "manrope-semibold.ttf"), font(18)
    a, sep, b = "наш сервис", "·", "STEREOSAM.RU"
    gap = 12
    wtot = tw(f1, a) + gap * 2 + tw(f2, sep) + gap * 2 + tw(f2, b)
    x = cx - wtot // 2
    y = 500
    d.text((x, y), a, font=f1, fill=MUTED)
    x += tw(f1, a) + gap
    d.text((x, y - 1), sep, font=f2, fill=MUTED)
    x += tw(f2, sep) + gap
    d.text((x, y - 1), b, font=f2, fill=(160, 195, 240, 255))
    return im


def draw_confetti(d, t):
    for p in PARTS:
        j = t - p["t0"]
        if j <= 0 or j >= p["life"]:
            continue
        u = j / p["life"]
        x = p["x"] + p["vx"] * j
        y = p["y"] + p["vy"] * j + 0.5 * 1150 * j * j
        if y > CH + 20 or x < -20 or x > CW + 20:
            continue
        a = int(255 * min(1.0, (1 - u) * 2.2))
        col = p["col"] + (a,)
        if p["streak"]:
            d.line([(x, y), (x - p["vx"] * 0.035, y - p["vy"] * 0.035)], fill=col, width=2)
        else:
            ang = math.radians(p["rot"] + p["spin"] * j * 57.3)
            dx, dy = math.cos(ang), math.sin(ang)
            hw, hh = p["w"] / 2, p["h"] / 2
            pts = [(x + dx * hw - dy * hh, y + dy * hw + dx * hh),
                   (x + dx * hw + dy * hh, y + dy * hw - dx * hh),
                   (x - dx * hw + dy * hh, y - dy * hw - dx * hh),
                   (x - dx * hw - dy * hh, y - dy * hw + dx * hh)]
            d.polygon(pts, fill=col)


def draw_fireworks(d, t):
    """Spokes shooting out from a point with a dot at each tip, plus an expanding faint ring. Drawn
    under the text layer, so it can never sit on a glyph."""
    for k, (t0, fx, fy, rmax, nsp, col) in enumerate(FIREWORKS):
        j = t - t0
        if j <= 0 or j >= FW_LIFE:
            continue
        u = j / FW_LIFE
        r = rmax * (1 - (1 - u) ** 2)          # ease-out expansion
        fade = 1.0 if u < 0.45 else max(0.0, 1 - (u - 0.45) / 0.55)
        a = int(255 * fade)
        cx, cy = fx * CW, fy * CH
        for s in range(nsp):
            ang = 2 * math.pi * s / nsp + FW_JITTER[k][s]
            inner = r * (0.34 + 0.05 * (s % 3))
            x0, y0 = cx + math.cos(ang) * inner, cy + math.sin(ang) * inner
            x1, y1 = cx + math.cos(ang) * r, cy + math.sin(ang) * r
            d.line([(x0, y0), (x1, y1)], fill=col + (a,), width=2)
            rr = 2.4 * fade
            d.ellipse([x1 - rr, y1 - rr, x1 + rr, y1 + rr], fill=col + (int(a * 0.9),))
        ra = int(a * 0.30)
        d.ellipse([cx - r * 0.82, cy - r * 0.82, cx + r * 0.82, cy + r * 0.82],
                  outline=col + (ra,), width=1)
        dc = 3.0 * fade
        d.ellipse([cx - dc, cy - dc, cx + dc, cy + dc], fill=(255, 255, 255, int(a * 0.75)))


def place(canvas, img, s, dy, alpha, ccx, ccy):
    w, h = max(1, round(img.width * s)), max(1, round(img.height * s))
    art = img.resize((w, h), Image.BOX) if (w, h) != img.size else img
    if alpha < 0.999:
        r, g, b, a = art.split()
        art = Image.merge("RGBA", (r, g, b, a.point(lambda v: int(v * alpha))))
    canvas.paste(art, (round(ccx - w / 2), round(ccy + dy - h / 2)), art)


def pop_state(t, dur):
    """drop-in -> press -> release -> hop -> hold -> collapse into the pill slot."""
    IN, PRESS, REL, HOP, COLL = 0.50, 0.22, 0.20, 0.62, 0.70
    if t < IN:
        e = 1 - (1 - t / IN) ** 3
        return 0.90 + 0.10 * e, -110 * (1 - e), min(1.0, t / 0.30), 1.0
    if t < IN + PRESS:
        u = (t - IN) / PRESS
        return 1 + 0.014 * (3 * u * u - 2 * u * u * u), 0, 1.0, 1.0
    if t < IN + PRESS + REL:
        u = (t - IN - PRESS) / REL
        return 1.014 - 0.014 * (1 - (1 - u) ** 3), 0, 1.0, 1.0
    if t < IN + PRESS + REL + HOP:
        j = t - IN - PRESS - REL
        lift = 20.0
        if j < 0.28:
            dy = -lift * (1 - (1 - j / 0.28) ** 2)
        elif j < 0.52:
            u = (j - 0.28) / 0.24
            dy = -lift * (1 - u * u)
        else:
            u = (j - 0.52) / 0.10
            dy = -3.0 * (1 - u)
        return 1.0 + 0.006 * (-dy / lift), dy, 1.0, 1.0
    if t < dur - COLL:
        return 1.0, 0.0, 1.0, 1.0
    u = min(1.0, max(0.0, (t - (dur - COLL)) / COLL))
    e = u * u
    return 1.0 - 0.42 * e, 210 * e, (1 - u) ** 1.5, 1.0 - e


def render_popup(base, text):
    d = os.path.join(JOB, "keywords", "popup")
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    dur = POP_END - POP_START
    n = int(round(dur * FPS)) + 1
    for i in range(n):
        t = i / FPS
        s, dy, a, _ = pop_state(t, dur)
        canvas = Image.new("RGBA", (1280, 648), (0, 0, 0, 0))
        art = base.copy()
        dd = ImageDraw.Draw(art)
        draw_confetti(dd, t)
        draw_fireworks(dd, t)
        art.alpha_composite(text)
        place(canvas, art, s, dy, a, CX0 + CW // 2, CY0 + CH // 2)
        canvas.save(f"{d}/f_{i:04d}.png")
    return n, dur


def render_pill(master):
    """The blue plate, same gesture as the plaque: rise from behind the caption plate, press, two
    hops, then it simply stays — the author asked for it to become the thin plate, not to leave."""
    d = os.path.join(JOB, "keywords", "pill")
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    CW2, CH2, OX, OY = 1040, 120, 0, 580
    mw, mh = master.size
    cx = (0 + PW / 2 - OX) * SS
    cy = (604 + PH / 2 - OY) * SS
    dur = PILL_END - PILL_START
    n = int(round(dur * FPS)) + 1
    for i in range(n):
        sc, dy, a = state(i / FPS, dur)
        w, h = round(mw * sc), round(mh * sc)
        img = master.resize((w, h), Image.BOX)
        if a < 0.999:
            r, g, b, al = img.split()
            img = Image.merge("RGBA", (r, g, b, al.point(lambda v: int(v * a))))
        canvas = Image.new("RGBA", (CW2 * SS, CH2 * SS), (0, 0, 0, 0))
        canvas.paste(img, (round(cx - w / 2), round(cy + dy * SS - h / 2)))
        canvas.resize((CW2, CH2), Image.BOX).save(f"{d}/f_{i:04d}.png")
    return n, (CW2, CH2, OX, OY)


def main():
    base, text = card_base(), card_text()
    base.save(f"{JOB}/keywords_card.png")
    n_pop, dur_pop = render_popup(base, text)
    plate = blue_plate()
    plate.save(f"{JOB}/plate_blue.png")
    master = plate.resize((PW * SS, PH * SS), Image.BOX)
    n_pill, canvas = render_pill(master)
    json.dump({
        "fps": FPS,
        "overlays": [
            {"dir": f"{JOB}/keywords/popup/f_%04d.png", "start": round(POP_START, 3),
             "end": round(POP_END, 3), "canvas": [1280, 648, 0, 0], "frames": n_pop,
             "why": "анонс сервиса по Вордстату: «вот сервис по ворстату я хочу сделать…» 145.80"},
            {"dir": f"{JOB}/keywords/pill/f_%04d.png", "start": round(PILL_START, 3),
             "end": round(PILL_END, 3), "canvas": list(canvas), "frames": n_pill,
             "why": "окно схлопнулось в узкую синюю плашку и остаётся до конца"},
        ],
    }, open(f"{JOB}/keywords_manifest.json", "w"), ensure_ascii=False, indent=1)
    print(f"popup {POP_START}..{POP_END} ({dur_pop:.2f}s) frames={n_pop} canvas 1280x648 @ 0,0")
    print(f"pill  {PILL_START}..{PILL_END} frames={n_pill} canvas {canvas}")
    print(f"total {n_pop + n_pill} frames")


if __name__ == "__main__":
    main()
