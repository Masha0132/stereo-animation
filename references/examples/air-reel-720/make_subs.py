#!/usr/bin/env python3
r"""
Subtitles for the «нужен ли комп для ИИ» frame, laid out inside the dark panel.

Same construction the author accepted for the 16x9 air cut (layout_16x9_2026-11-30_13-38-00):

  * layer 0 - the whole line in gold, timed to the CUE window, so the block stands complete
    instead of filling in line by line;
  * layer 1 - one event per word carrying the identical line string at the identical \pos,
    every other word wrapped in {\alpha&HFF&} and the active word in {\alpha&H00&}{\c<purple>}.
    Because the string is identical, the purple word lands exactly on the gold one: no measured
    x-offsets, no doubled text. No \fad on these - words last 0.08-0.4 s, a 120 ms fade would
    start before the word is over.

Metrics come from the author's mockup /root/workspace/photo_2026-12-11_17-08-39.jpg, which is
drawn at this exact frame size: 6 lines, line pitch 52 px, gold, centred in the field. Our panel
is wider than the mockup's column (484 px vs ~390), so the block is scaled up to keep the same
fill of the field rather than the same absolute size.

usage: make_subs.py [OUT_FILE]
"""
import json
import sys

from PIL import ImageFont

SRC = "/workspace/stereo-animation-jobs/job-komponent-dlya-ii-2026-12-15/transcript.json"
OUT = "/workspace/stereo-animation-jobs/job-komponent-dlya-ii-2026-12-15/subtitles.ass"

FONT_PATH = "/usr/share/fonts/truetype/manrope/manrope-extrabold.ttf"
FONT_NAME = "Manrope ExtraBold"      # the weight lives in the family name, so Bold=0
FONT_SIZE = 40
OUTLINE = 4

# rev. 8: the caption line is given the plaque's own width and axis.
# rev. 9: the card behind the text was cut to that box too.
# rev. 10: the author rejected that as trimming - «как было, субтитры шли до видео спикера», and both
# plates must be «идентичного размера по всем параметрам». So the card and the pill are now the SAME
# rectangle, 1020x51 at x 0..1020 (flush left, ending at the speaker window), and the text box is
# that card with 20 px of inner padding on each side.
FIELD_X0, FIELD_X1 = 20, 1000
FIELD_Y0, FIELD_Y1 = 677, 705
MAX_LINE_W = 980                     # the plate's width minus 2x20 px; longest word is 348 px
MAX_LINES = 1                        # the author asked for a single line
MAX_DUR = 5.0
LINE_PITCH = 50                      # unused with one line, kept for the ink-span formula
ANCHOR_Y = (FIELD_Y0 + FIELD_Y1) // 2
ALIGN = "an5"
MAX_GAP = 0.9
MAX_DUR = 8.0
LEAD, TAIL = 0.06, 0.25
FADE_IN, FADE_OUT = 120, 120
BASE_COLOR = "&H004AE9FF"            # gold #FFE94A
ACCENT_COLOR = "&HC15BEA"            # brand Purple - the word being spoken

# --- ASR clean-up, positional so each edit lands exactly once ---------------------
# (context tuple, index in the tuple to replace, replacement)
WORD_FIX = [
    (("говорим", "про", "клода,"), 2, "Клода,"),          # slide: «Claude Code и Codex»
    (("захочу", "че-то"), 1, "что-то"),
    (("там", "че-то"), 1, "что-то"),
    (("дальше", "чё-то,"), 1, "что-то,"),
    (("сервис", "по", "ворстату"), 2, "Вордстату"),
    (("с", "вортстата"), 1, "Вордстата"),
    (("запросы", "квартстату,"), 1, "Вордстату,"),
    (("другая", "ЛНка"), 1, "нейронка"),                  # «другая» is feminine
    (("штуку", "сделаем,", "чё", "думаешь?"), 2, "что"),  # a real question here
    (("как", "раз", "вот", "Кодекс"), 3, "Codex"),        # slide: «Claude Code и Codex»
]
# capital mid-sentence: the ASR opened a word that continues the clause
LOWER = [(("что-то", "делать", "с", "Чатом..."), 3, "чатом...")]
# one ASR token that is really two words; timing is split by character length
SPLIT = {"СИИ": ["с", "ИИ"]}

font = ImageFont.truetype(FONT_PATH, FONT_SIZE)


def width(text):
    b = font.getbbox(text)
    return b[2] - b[0]


def correct(words):
    """Apply WORD_FIX / LOWER / SPLIT positionally, return (words, log)."""
    log = []
    for ctx, idx, repl in WORD_FIX + LOWER:
        hit = None
        for i in range(len(words) - len(ctx) + 1):
            if tuple(w["word"] for w in words[i:i + len(ctx)]) == tuple(ctx):
                if hit is not None:
                    log.append(f"AMBIGUOUS {ctx} -> {repl}")
                    hit = None
                    break
                hit = i
        if hit is None:
            log.append(f"NOT FOUND {ctx} -> {repl}")
            continue
        words[hit + idx]["word"] = repl
        log.append(f"ok {ctx} -> {repl} @{words[hit]['start']:.2f}")

    out = []
    for w in words:
        parts = SPLIT.get(w["word"])
        if not parts:
            out.append(w)
            continue
        span = w["end"] - w["start"]
        tot = sum(len(p) for p in parts)
        t = w["start"]
        for p in parts:
            d = span * len(p) / tot
            out.append({"word": p, "start": round(t, 3), "end": round(t + d, 3)})
            t += d
        log.append(f"split {w['word']} -> {' '.join(parts)} @{w['start']:.2f}")
    return out, log


def wrap_lines(words):
    lines, cur, cur_w = [], [], ""
    for w in words:
        cand = (cur_w + " " + w["word"]).strip()
        if cur and width(cand) > MAX_LINE_W:
            lines.append(cur)
            cur, cur_w = [w], w["word"]
        else:
            cur.append(w)
            cur_w = cand
    if cur:
        lines.append(cur)
    return lines


def build_cues(words):
    cues, cur = [], []
    for w in words:
        if cur:
            gap = w["start"] - cur[-1]["end"]
            dur = w["end"] - cur[0]["start"]
            if gap > MAX_GAP or dur > MAX_DUR or len(wrap_lines(cur + [w])) > MAX_LINES:
                cues.append(cur)
                cur = [w]
            else:
                cur.append(w)
        else:
            cur = [w]
    if cur:
        cues.append(cur)
    return cues


def ts(t):
    t = max(0.0, t)
    return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


def overlay_text(line_words, k):
    parts = []
    for j, w in enumerate(line_words):
        if j == k:
            parts.append(f"{{\\alpha&H00&}}{{\\c{ACCENT_COLOR}}}{w['word']}")
        else:
            parts.append(f"{{\\alpha&HFF&}}{w['word']}")
    return " ".join(parts)


def main():
    out_path = sys.argv[1] if len(sys.argv) > 1 else OUT
    raw = []
    for seg in json.load(open(SRC, encoding="utf-8"))["segments"]:
        raw.extend(seg.get("words") or [])
    if not raw:
        sys.exit("no word timings in transcript")
    words, log = correct([dict(w) for w in raw])

    cx = (FIELD_X0 + FIELD_X1) // 2
    events, cues = [], build_cues(words)
    for ci, c in enumerate(cues):
        start = c[0]["start"] - LEAD
        end = c[-1]["end"] + TAIL
        if ci + 1 < len(cues):
            end = min(end, cues[ci + 1][0]["start"] - 0.02)
        lines = wrap_lines(c)
        for li, line in enumerate(lines):
            y = round(ANCHOR_Y + (li - (len(lines) - 1) / 2) * LINE_PITCH)
            if end <= start:
                continue
            pos = f"{{\\{ALIGN}\\pos({cx},{y})\\fad({FADE_IN},{FADE_OUT})}}"
            pos_hi = f"{{\\{ALIGN}\\pos({cx},{y})}}"
            base = " ".join(w["word"] for w in line)
            events.append((start, end, f"{pos}{base}", 0))
            for k, w in enumerate(line):
                s = max(w["start"] - 0.02, start)
                e = min(w["end"] + 0.04, end)
                if e > s:
                    events.append((s, e, f"{pos_hi}{overlay_text(line, k)}", 1))

    header = f"""[Script Info]
ScriptType: v4.00+
WrapStyle: 2
ScaledBorderAndShadow: yes
PlayResX: 1280
PlayResY: 720

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,{FONT_NAME},{FONT_SIZE},{BASE_COLOR},{ACCENT_COLOR},&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,{OUTLINE},0,2,15,15,20,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events.sort(key=lambda e: (e[0], e[3]))
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(header)
        for s, e, text, layer in events:
            f.write(f"Dialogue: {layer},{ts(s)},{ts(e)},Sub,,0,0,0,,{text}\n")

    n_base = sum(1 for e in events if e[3] == 0)
    n_hi = len(events) - n_base
    spans = sorted((s, e) for s, e, _, l in events if l == 0)
    merged = []
    for s, e in spans:
        if merged and s <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], e)
        else:
            merged.append([s, e])
    on = sum(e - s for s, e in merged)
    print("\n".join("  " + l for l in log if not l.startswith("ok")))
    print(f"cues={len(cues)} lines={n_base} highlight-events={n_hi} total={len(events)}")
    print(f"subtitle blocks on screen {on:.1f} s of 214.2 s ({100 * on / 214.166667:.0f}%)")
    print(f"lines per cue: min {min(len(wrap_lines(c)) for c in cues)} max {max(len(wrap_lines(c)) for c in cues)}")
    print(f"longest line {max(width(' '.join(w['word'] for w in l)) for c in cues for l in wrap_lines(c)):.0f} px in a {MAX_LINE_W} px box")
    print(f"field x {FIELD_X0}..{FIELD_X1} centre {cx}; anchor y {ANCHOR_Y}; pitch {LINE_PITCH}")
    print(f"-> {out_path}")


main()
