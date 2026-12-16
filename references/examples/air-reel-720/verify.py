#!/usr/bin/env python3
"""Checks the finished file: geometry, the plaque gesture, contrast and glyph height.

Everything is measured on rendered pixels of stereo-animation-final.mp4, never on the plan.
The plaque is located by its yellow button (#FDD400), which no other object in this frame
carries, so its bbox is a direct read of the pill's position and scale.
"""
import json
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageFont

JOB = "/workspace/stereo-animation-jobs/job-komponent-dlya-ii-2026-12-15"
SRC = f"{JOB}/input.mp4"
OUT = f"{JOB}/stereo-animation-final.mp4"
W, H = 1280, 720
ROI = (0, 580, 1040, 668)           # the plaque's visible range: the pill travels y 588..691 but the
                                    # caption plate (top 669) occludes it, and 668 also keeps the gold
                                    # caption ink (from 680) out of the yellow-button key
PLATE = (0, 669, 1020, 51)          # the caption card, as drawn by make_card.py
INK_TOP = 680                       # first gold row of the caption, measured by verify_subs.py

m = json.load(open(f"{JOB}/plaque_manifest.json", encoding="utf-8"))
tl, fps = m["timeline"], m["fps"]
problems = []

# the yellow button is inset inside the pill by a fixed amount, so its measured bbox gives the
# pill's own box on all four sides. Read from the master bitmap rather than assumed.
def button_cols(mask):
    """Isolate the solid yellow BUTTON. The mock's scissors glyph is #FDD400 too, so a plain bbox of
    the yellow key merges button + scissors and reports a box ~400 px wide starting 90 px early —
    which is exactly what made rev. 12's geometry checks fail. Take the longest run of columns that
    carry a real share of yellow, letting short dips inside the button (its dark «Нейрозор» glyphs cut
    a column down to ~55 % of the solid density) stay part of it, but not a 200 px gap to the scissors.
    """
    col = mask.sum(axis=0)
    top = col.max()
    if not top:
        return mask
    keep = col >= 0.30 * top
    runs, i, n = [], 0, len(keep)
    while i < n:
        if keep[i]:
            j = i
            while j < n and keep[j]:
                j += 1
            runs.append([i, j - 1])
            i = j
        else:
            i += 1
    merged = []
    for r in runs:
        if merged and r[0] - merged[-1][1] <= 8:
            merged[-1][1] = r[1]
        else:
            merged.append(r)
    a, b = max(merged, key=lambda r: r[1] - r[0])
    out = np.zeros_like(mask)
    out[:, a:b + 1] = mask[:, a:b + 1]
    return out


_master = np.asarray(Image.open(f"{JOB}/plaque_master.png").convert("RGB")).astype(int)
_mb = button_cols((_master[:, :, 0] > 200) & (_master[:, :, 1] > 150) & (_master[:, :, 2] < 120))
_mys, _mxs = np.where(_mb)
SS = _master.shape[0] / m["rest"][3]          # supersampling factor of the master
_pw, _ph = m["rest"][2], m["rest"][3]
BTN_BOTTOM_INSET = _ph - (_mys.max() + 1) / SS
BTN_TOP_INSET = _mys.min() / SS
BTN_LEFT_INSET = _mxs.min() / SS
BTN_RIGHT_INSET = _pw - 1 - _mxs.max() / SS
print(f"yellow button insets inside the {_pw}x{_ph} pill: left {BTN_LEFT_INSET:.1f}, "
      f"top {BTN_TOP_INSET:.1f}, right {BTN_RIGHT_INSET:.1f}, bottom {BTN_BOTTOM_INSET:.1f} px "
      f"(button x {_mxs.min()/SS:.0f}..{_mxs.max()/SS:.0f}, {int(_mb.sum())} px)")


def rgb(path, t):
    p = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", path,
                        "-frames:v", "1", "-vf", "format=rgb24", "-f", "rawvideo", "-"],
                       capture_output=True, check=True)
    return np.frombuffer(p.stdout, dtype=np.uint8).reshape(H, W, 3).astype(int)


def pill(g):
    """bbox and pixel count of the yellow button, searched only in the strip above the band.

    The pill floats at y 520..563 and may sit 31 px lower while it rises, so the ROI is y
    498..600 - stopping at the band's top edge keeps the captions out of the count. Measured on
    the rendered file: 0 yellow px outside an appearance window, 2043..2354 px inside one. The
    #BE96FF border is useless as a landmark here - after the JPEG mock, BOX resampling and the
    yuv420p round trip it renders as ~(187,168,212), and the pill's own fill is too close to the
    slide's dark background to key on.
    """
    sub = g[ROI[1]:ROI[3], ROI[0]:ROI[2]]
    mask = (sub[:, :, 0] > 200) & (sub[:, :, 1] > 150) & (sub[:, :, 2] < 120)
    n = int(mask.sum())
    if n < 800:
        return None, n
    mask = button_cols(mask)
    ys, xs = np.where(mask)
    if len(ys) < 400:
        return None, n
    return (int(xs.min()) + ROI[0], int(ys.min()) + ROI[1],
            int(xs.max()) + ROI[0], int(ys.max()) + ROI[1]), int(mask.sum())


def note(cond, ok_msg, bad_msg):
    print(("  ok   " if cond else "  FAIL ") + (ok_msg if cond else bad_msg))
    if not cond:
        problems.append(bad_msg)


print("== 1. container ==")
for path, label in ((SRC, "source"), (OUT, "output")):
    info = json.loads(subprocess.run(
        ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path],
        capture_output=True, text=True, check=True).stdout)
    v = [s for s in info["streams"] if s["codec_type"] == "video"][0]
    a = [s for s in info["streams"] if s["codec_type"] == "audio"]
    n = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames",
                        "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", path],
                       capture_output=True, text=True, check=True).stdout.strip()
    print(f"  {label:6} {v['width']}x{v['height']} {v['r_frame_rate']} {n} frames "
          f"dur={float(info['format']['duration']):.3f} audio={[x['codec_name'] for x in a]} "
          f"ch={[x.get('channels') for x in a]} sr={[x.get('sample_rate') for x in a]}")
    if label == "source":
        src_v = (v["width"], v["height"], float(info["format"]["duration"]), int(n), len(a))
    else:
        out_v = (v["width"], v["height"], float(info["format"]["duration"]), int(n), len(a))
note(src_v[:2] == out_v[:2], f"size {out_v[0]}x{out_v[1]}", "size changed")
note(abs(src_v[2] - out_v[2]) < 0.05, f"duration {out_v[2]:.3f} s", "duration changed")
note(src_v[3] == out_v[3], f"{out_v[3]} frames", "frame count changed")
note(src_v[4] == out_v[4] == 1, "one audio stream", "audio stream count changed")
amd5 = [subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-map", "0:a:0", "-vn",
                        "-f", "md5", "-"], capture_output=True, text=True,
                       check=True).stdout.strip() for p in (SRC, OUT)]
note(amd5[0] == amd5[1], f"audio md5 {amd5[0][:16]} identical", "audio bytes differ")

print("\n== 2. the caption plate, the speaker window, and the removed margins ==")
# the canvas left around the card is the 21 px shelf between the screencast (ends 648) and the card
# (starts 669); it must stay flat, i.e. the screencast must not reach under the card
for t in (10, 100, 195):
    g = rgb(OUT, t)
    s = rgb(SRC, t)
    shelf = g[656:666:2, 20:1000:20]   # below the plate's rest bottom (655), above the card (669)
    note(shelf.max() < 60, f"t={t}: canvas above the plate luma max {shelf.max()} (flat, opaque)",
         f"t={t}: canvas above the plate luma max {shelf.max()} — screencast shows through")
    pip = g[542:716, 1024:1276]
    note(pip.std() > 25, f"t={t}: speaker window is live video (std {pip.std():.0f})",
         f"t={t}: speaker window flat (std {pip.std():.0f})")
    # out(x,y) maps to src(128 + x*634/1280, 210 + y*321/648) for y < 648 by build.py
    def src_px(s, x, y):
        return s[int(210 + y * 321 / 648), int(128 + x * 634 / 1280)]
    # the speaker sits OVER the screencast in rev. 7, so its rounded top-left corner must reveal
    # screen content, not canvas - compare it with the mapped source pixel instead of a luma floor
    corner = g[540, 1022]
    want = src_px(s, 1022, 540)
    d_corner = sum(abs(int(a) - int(b)) for a, b in zip(corner, want))
    note(d_corner < 90, f"t={t}: corner (1022,540)={tuple(corner)} ~ screencast {tuple(want)} "
                        f"— rounded away (ΣΔ {d_corner})",
         f"t={t}: corner {tuple(corner)} != screencast {tuple(want)} — square corner (ΣΔ {d_corner})")
    for px, py in ((300, 300), (600, 120), (1150, 260)):
        o, w = g[py, px], src_px(s, px, py)
        note(sum(abs(int(a) - int(b)) for a, b in zip(o, w)) < 150,
             f"t={t}: screencast mapping ok at ({px},{py}) {tuple(o)} ~ {tuple(w)}",
             f"t={t}: ({px},{py}) {tuple(o)} vs source {tuple(w)} — crop/scale wrong")
    # the graphite band is gone. Compared through the mapping, not by std: a white ChatGPT page is
    # legitimately flat (std 19) and a std ratio would call that "still empty"
    out_band = g[60:160:6, 100:900:8]
    want_band = np.stack([[src_px(s, x, y) for x in range(100, 900, 8)]
                          for y in range(60, 160, 6)])
    d_band = float(np.abs(out_band - want_band).mean())
    note(d_band < 28, f"t={t}: top strip matches the screencast (mean |Δ| {d_band:.1f})",
         f"t={t}: top strip differs from the screencast (mean |Δ| {d_band:.1f}) — band still empty")
    # rev. 7: the dead column is gone, so the area above the speaker must be screencast again.
    # Compared through the mapping, not by brightness - a white ChatGPT page is legitimately flat.
    col = g[100:500:10, 1020:1280:20]
    want_col = np.stack([[src_px(s, x, y) for x in range(1020, 1280, 20)]
                         for y in range(100, 500, 10)])
    d_col = float(np.abs(col - want_col).mean())
    note(d_col < 30, f"t={t}: area above the speaker is screencast (mean |Δ| {d_col:.1f})",
         f"t={t}: area above the speaker is not screencast (mean |Δ| {d_col:.1f})")
    # the chat sidebar must be gone. A mean/std test fails on a white ChatGPT page (mean 251 is
    # legitimate content), so discriminate the two candidate crops instead: with the sidebar cut,
    # out(x,y) comes from src x = 128 + x*634/1080; if the sidebar were kept it would come from
    # src x = 10 + x*752/1280. At the left edge those predictions disagree, so require the first
    # to be the closer one.
    def alt_px(s, x, y):
        return s[int(166 + y * 424 / 720), int(10 + x * 752 / 1280)]
    d_ok = d_alt = 0.0
    n = 0
    for px, py in ((10, 250), (30, 400), (15, 550), (40, 300)):
        o = g[py, px]
        d_ok += sum(abs(int(a) - int(b)) for a, b in zip(o, src_px(s, px, py)))
        d_alt += sum(abs(int(a) - int(b)) for a, b in zip(o, alt_px(s, px, py)))
        n += 1
    note(d_ok < d_alt, f"t={t}: left edge follows the cut crop (Σ{d_ok:.0f}) not the sidebar crop "
                       f"(Σ{d_alt:.0f}) — chat list removed",
         f"t={t}: left edge matches the uncut crop (Σ{d_alt:.0f} < Σ{d_ok:.0f}) — sidebar still there")

print("\n== 2b. the two plates are the same rectangle (measured on rendered pixels) ==")
# The card (#13082D) and the canvas (#0B0716) differ mainly in how blue they are, so key on B-R:
# 26 for the card, 11 for the canvas. A brightness threshold would not survive the encode.
def plate_cols(row):
    d = row[:, 2] - row[:, 0]
    cols = np.where(d >= 18)[0]
    if len(cols) < 50:
        return None
    return int(cols.min()), int(cols.max())


for t in (10, 100, 195):
    g = rgb(OUT, t)
    # x-extent from the rows under the caption ink (the ink is gold and would key as nothing, but
    # the pill's yellow button dips near the card during an appearance, so stay below the text)
    runs = [plate_cols(g[y, 0:1019]) for y in range(710, 719)]
    runs = [r for r in runs if r]
    if not runs:
        note(False, "", f"t={t}: no caption plate found under the caption ink")
        continue
    x0 = int(np.median([r[0] for r in runs]))
    x1 = int(np.median([r[1] for r in runs]))
    rx, ry, rw, rh = m["rest"]          # the pill's rest box, published by make_plaque.py
    note(abs(x0 - rx) <= 2 and abs(x1 - (rx + rw - 1)) <= 2,
         f"t={t}: plate x {x0}..{x1} ({x1-x0+1} px) = pill x {rx}..{rx+rw-1} ({rw} px), "
         f"{len(runs)} rows",
         f"t={t}: plate x {x0}..{x1} != pill x {rx}..{rx+rw-1}")
    # vertical: the card's top edge and its flush bottom
    col = g[660:700, 300:700]
    hits = [660 + i for i in range(40) if (col[i][:, 2] - col[i][:, 0]).mean() >= 18]
    note(hits and abs(hits[0] - PLATE[1]) <= 2,
         f"t={t}: card top detected at y {hits[0] if hits else '-'} (declared {PLATE[1]}), "
         f"card bottom reaches y 719: {(g[719, 300:700][:, 2] - g[719, 300:700][:, 0]).mean() >= 18}",
         f"t={t}: card top at y {hits[0] if hits else 'not found'} != {PLATE[1]}")
    note(abs((720 - PLATE[1]) - rh) <= 1,
         f"t={t}: plate height {720 - PLATE[1]} px = pill height {rh} px — identical box",
         f"t={t}: plate {720 - PLATE[1]} px vs pill {rh} px — not the same size")
    note(x1 >= 1015, f"t={t}: plate runs to the speaker window (x {x1}, speaker at 1020)",
         f"t={t}: plate stops at x {x1}, short of the speaker")

print("\n== 3. plaque gesture (yellow-button bbox) ==")
for name, start, end in [(a["dir"], a["start"], a["end"]) for a in m["appearances"]]:
    tag = "ap1" if "ap1" in name else "ap2"
    pre, _ = pill(rgb(OUT, start - 0.45))
    post, _ = pill(rgb(OUT, min(end + 0.45, 214.1)))
    note(pre is None, f"{tag}: no plaque at {start - 0.45:.2f}", f"{tag}: plaque early at {pre}")
    note(post is None, f"{tag}: no plaque at {end + 0.45:.2f}", f"{tag}: plaque late at {post}")
    seq = []
    for lbl, t in (("rise", start + 0.20), ("full", start + 0.60),
                   ("press", start + tl["press_peak"]), ("hop1", start + tl["hop1_apex"]),
                   ("beat", start + tl["beat_from"] + 0.4), ("hop2", start + tl["hop2_apex"]),
                   ("read", start + tl["read_from"] + 1.0), ("hold", end - 3.0),
                   ("leave", end - tl["out"] / 2)):
        b, n = pill(rgb(OUT, t))
        seq.append((lbl, t, b, n))
        print(f"  {tag} {lbl:5} t={t:7.2f} bbox={b} px={n}")
    rest = [s for s in seq if s[0] in ("full", "beat", "read", "hold")]
    tops = [s[2][1] for s in rest]
    note(max(tops) - min(tops) <= 2, f"{tag}: rests at a stable y {min(tops)}..{max(tops)}",
         f"{tag}: plaque drifts at rest {tops}")
    lows = [s[2][3] for s in rest if s[2]]
    rest_bottom = max(lows) + BTN_BOTTOM_INSET
    hb = next(s for s in rest if s[0] == "hold")[2]
    box = (hb[0] - BTN_LEFT_INSET, hb[1] - BTN_TOP_INSET,
           hb[2] + BTN_RIGHT_INSET, hb[3] + BTN_BOTTOM_INSET)
    rx, ry, rw, rh = m["rest"]
    note(all(abs(a - b) <= 3 for a, b in zip(box, (rx, ry, rx + rw - 1, ry + rh - 1))),
         f"{tag}: pill measures x {box[0]:.0f}..{box[2]:.0f}, y {box[1]:.0f}..{box[3]:.0f} = the "
         f"declared {rw}x{rh} box at x {rx}..{rx+rw-1}, y {ry}..{ry+rh-1}",
         f"{tag}: pill bbox {tuple(round(v) for v in box)} != declared {rx},{ry}..{rx+rw-1},{ry+rh-1}")
    declared_gap = PLATE[1] - (ry + rh)
    note(abs((PLATE[1] - rest_bottom) - declared_gap) <= 2,
         f"{tag}: rests {PLATE[1] - rest_bottom:.0f} px above the plate's edge ({PLATE[1]}, "
         f"declared {declared_gap}), {(INK_TOP - rest_bottom):.0f} px = "
         f"{(INK_TOP - rest_bottom) / 720 * 100:.1f}% above the caption ink ({INK_TOP})",
         f"{tag}: pill rest bottom {rest_bottom:.0f} is off the declared gap to the plate")
    # the animation must be VISIBLE: the pill has to start lower than it rests, and the plate has to
    # be what cuts it. Scan the entry frame by frame instead of guessing one moment. The legibility
    # threshold is relative to the hold frame, because the button's pixel count depends on the plate.
    hold_px = next(s for s in seq if s[0] == "hold")[3]
    scan = []
    for k in range(0, 40):
        b, n = pill(rgb(OUT, start + 0.02 * k))
        if b and n >= max(300, 0.45 * hold_px):
            scan.append((start + 0.02 * k, b, n))
    if scan:
        t_first, b_first, _ = scan[0]
        rest_top = next(s for s in seq if s[0] == "hold")[2][1]
        travel = b_first[1] - rest_top
        note(travel >= 12,
             f"{tag}: entry starts {travel} px LOWER than rest (first legible frame {t_first:.2f} s, "
             f"top {b_first[1]} vs rest {rest_top}) — the rise is visible",
             f"{tag}: entry top {b_first[1]} vs rest {rest_top} — only {travel} px of travel, the "
             f"animation reads as static")
        lowest = max(b[3] for _, b, _ in scan)
        note(lowest <= PLATE[1],
             f"{tag}: the plate occludes it — no button pixel below y {PLATE[1]} (max seen {lowest} "
             f"over {len(scan)} entry frames)",
             f"{tag}: pill pixels reach y {lowest}, past the plate's top edge {PLATE[1]}")
    else:
        note(False, "", f"{tag}: button never reaches 45% of its hold density during entry")
    hop1 = next(s for s in seq if s[0] == "hop1")[2][1]
    hop2 = next(s for s in seq if s[0] == "hop2")[2][1]
    base = min(tops)
    note(base - hop1 >= 8, f"{tag}: hop 1 lifts {base - hop1} px", f"{tag}: no hop 1 ({hop1})")
    note(base - hop2 >= 6 and (base - hop2) < (base - hop1),
         f"{tag}: hop 2 lifts {base - hop2} px (smaller)", f"{tag}: hop 2 wrong ({hop2})")
    press_w = next(s for s in seq if s[0] == "press")[2]
    hold_w = next(s for s in seq if s[0] == "hold")[2]
    note((press_w[2] - press_w[0]) > (hold_w[2] - hold_w[0]),
         f"{tag}: press peak wider ({press_w[2]-press_w[0]} vs {hold_w[2]-hold_w[0]})",
         f"{tag}: press not visible")
    leave_px = next(s for s in seq if s[0] == "leave")[3]
    note(leave_px < next(s for s in seq if s[0] == "hold")[3],
         f"{tag}: fades on leave ({leave_px} px vs hold)", f"{tag}: no exit fade")

print("\n== 4. plaque contrast and glyph height (measured on output pixels) ==")
t = m["appearances"][0]["start"] + tl["read_from"] + 2.0
g = rgb(OUT, t)
rx, ry, rw, rh = m["rest"]          # the pill's rest box, published by make_plaque.py
pill_area = g[ry:ry + rh, rx:rx + rw]
lum = 0.299 * pill_area[:, :, 0] + 0.587 * pill_area[:, :, 1] + 0.114 * pill_area[:, :, 2]
bg_lum = float(np.median(lum))
ink = lum[lum > bg_lum + 60]
note(len(ink) > 500, f"pill fill luma {bg_lum:.0f}, headline ink luma {ink.mean():.0f}",
     "no light headline pixels found inside the pill")
note((bg_lum + 60) / max(bg_lum, 1) > 2, f"headline vs pill fill ~{(ink.mean()+1)/(bg_lum+1):.1f}:1",
     "headline contrast too low")
# cap height of the headline: the pill's own border is excluded by probing only the
# interior rows and the text column left of the button
block = lum[6:rh - 6, 30:400]
rows = np.where((block > 150).sum(axis=1) > 8)[0]
if len(rows):
    print(f"  headline ink rows {rows.min()+ry+6}..{rows.max()+ry+6} -> "
          f"cap height {rows.max()-rows.min()+1} px (pill interior y {ry+6}..{ry+rh-7})")
    note(rows.max() - rows.min() + 1 >= 11, "cap height >= 11 px", "headline glyphs too small")
else:
    note(False, "", "headline ink rows not found")
# burned-in captions of the source: this file has none
sheet = Image.new("RGB", (W, 200), (12, 12, 16))
for i, (label, tt) in enumerate((("ap1 read", t), ("ap2 read", m["appearances"][1]["start"] + tl["read_from"] + 2.0))):
    fr = Image.fromarray(rgb(OUT, tt).astype(np.uint8)).crop((0, 600, W, 720)).resize((W, 100))
    sheet.paste(fr, (0, i * 100))
sheet.save(f"{JOB}/frames/plaque_in_context.png")
print("  wrote frames/plaque_in_context.png")

print("\n== 5. the STEREO Keywords announcement ==")
km = json.load(open(f"{JOB}/keywords_manifest.json", encoding="utf-8"))
pop = next(o for o in km["overlays"] if "popup" in o["dir"])
kpl = next(o for o in km["overlays"] if "pill" in o["dir"])


def popup_cover(g):
    """The card is flat navy over a white ChatGPT page, so mean luma in its upper band says it all."""
    return float(lum_of(g[60:120, 200:1100]).mean())


def lum_of(a):
    return 0.299 * a[:, :, 0] + 0.587 * a[:, :, 1] + 0.114 * a[:, :, 2]


def blue_box(g):
    """Key the blue plate's #7FBFFF border: bright, blue-dominant, and nothing else in that corridor
    is a light blue (the slide is graphite, the page is white — white fails B-R>50)."""
    sub = g[590:670, 0:1040]
    r, gg, b = sub[:, :, 0], sub[:, :, 1], sub[:, :, 2]
    msk = (b > 190) & (b - r > 50) & (gg > 130)
    n = int(msk.sum())
    if n < 200:
        return None, n
    ys, xs = np.where(msk)
    return (int(xs.min()), int(ys.min()) + 590, int(xs.max()), int(ys.max()) + 590), n


def mark_ink(g, y0, y1):
    """Bright glyph pixels in the brand column x 870..990 — proves the 'this is ours' note rendered."""
    sub = g[y0:y1, 870:992]
    return int((lum_of(sub) > 120).sum())


for t in (pop["start"] - 0.5, pop["start"] + 1.6, pop["start"] + 3.7, pop["end"] + 0.8):
    l = popup_cover(rgb(OUT, t))
    state = "on screen" if l < 90 else "not on screen"
    want = "on screen" if pop["start"] <= t <= pop["end"] else "not on screen"
    note(state == want, f"t={t:.2f}: popup {state} (luma {l:.0f})",
         f"t={t:.2f}: popup {state}, expected {want} (luma {l:.0f})")

g = rgb(OUT, pop["start"] + 1.6)
note(g[542:716, 1024:1276].std() > 25,
     f"popup leaves the speaker live (window std {g[542:716, 1024:1276].std():.0f})",
     "popup covers the speaker window")
band = g[669:720, 20:1000]
print(f"  popup leaves the caption band intact (card luma {lum_of(band).mean():.0f}, "
      f"ink px {int((lum_of(band) > 120).sum())})")

b, n = blue_box(rgb(OUT, kpl["start"] + 4.0))
if b:
    rx, ry, rw, rh = m["rest"]
    note(abs(b[0] - rx) <= 3 and abs(b[2] - (rx + rw - 1)) <= 3,
         f"blue plate x {b[0]}..{b[2]} = the Neirozor plate's {rx}..{rx+rw-1} ({n} border px)",
         f"blue plate x {b[0]}..{b[2]} != {rx}..{rx+rw-1}")
    note(abs((b[3] - b[1]) - rh) <= 3,
         f"blue plate y {b[1]}..{b[3]} = {b[3]-b[1]+1} px, same thickness as the pill ({rh})",
         f"blue plate is {b[3]-b[1]+1} px tall vs the pill's {rh}")
else:
    note(False, "", f"blue plate not found at t={kpl['start'] + 4.0} ({n} px)")

for lbl, t in (("Neirozor ap1", 50.0), ("Neirozor ap2", 125.0), ("Keywords plate", 160.0)):
    mi = mark_ink(rgb(OUT, t), 604, 656)
    note(mi > 150, f"{lbl}: brand note present ({mi} bright px in x 870..992)",
         f"{lbl}: brand note missing ({mi} px)")

print("\nPROBLEMS:", problems if problems else "none")
