# Air-reel layout — the accepted frame-rebuild recipe (720p, 16:9)

This is the layout the author approved across 13 revisions of the reel «нужен ли комп для ИИ»
(job `stereo-animation-jobs/job-komponent-dlya-ii-2026-12-15`, final 2026-12-16). Use it when she asks
for «как в том ролике», «по макету», or the same treatment on another air recording.

A worked copy of every script lives in `references/examples/air-reel-720/`. Read that code together
with this page; the numbers below are the ones that survived review.

## 0. When this mode applies, and what it overrides

`SKILL.md` rules 1, 2, 4 and 5 describe the normal job: same frame, graphics drawn on top, rendered by
`scripts/render.py`. **This layout is not that.** It re-composes the footage — crops the screencast,
upscales it to the frame, floats a PiP speaker window, replaces the burned-in captions with its own
subtitle line, and draws background plates. `render.py` cannot do this and must not be forced to.

So when the author asks for this:

- build a **job-local `build.py`** with one ffmpeg filter graph (see §7), audio stream-copied;
- keep every other hard rule intact: same duration, same fps, same resolution, same audio bytes, no
  invented facts or logos (§8), and all the measured verification (§9);
- still write `animation-plan.json` as the record of the graphic layer and keep `--dry-run` passing —
  it documents intent even though the render does not go through it.

She has asked for this mode repeatedly, so it is authorized — but it is a *mode*, not the default.
For a video that already has the right frame, use `render.py`.

## 1. Frame budget (1280×720 reference)

Everything is expressed for 1280×720 and scales linearly; on 1920×1080 multiply by 1.5.

| zone | pixels | what it is |
|---|---|---|
| screencast | `0,0 1280×648` | the shared window, chat list and browser chrome cut away |
| canvas | `pad 1280×720` `#0B0716` | fills the strip under the screencast |
| caption plate | `0,669 1020×51` | the subtitle card |
| CTA plate | `0,604 1020×51` | the Neirozor / Keywords bar, 14 px above the card |
| speaker PiP | `1020,538 260×182` | flush right and bottom, only the top-left corner rounded |
| caption text | x 20…1000, y 677…705, anchor (510, 691) | one line, kegel 40 |

Two rules the author insisted on and reversed several times, so treat them as fixed:

- **The screencast owns the whole frame width.** Do not reserve a dead column so the PiP overlaps
  nothing — «зачем сделал полоску справа, не нужно, пусть там будет скринкаст». The PiP may sit over
  content.
- **All plates are one rectangle.** The CTA plate and the caption plate have the same x-span, the same
  width and the same height. She measures gaps as a percentage of frame height: the accepted gap from
  the plate's bottom to the caption ink is **26 px = 3.6 %**.

## 2. Cutting the screencast out of the source

Measure, never assume. On the source frame:

1. find the app window's content box by row/column runs that differ from the desktop background
   (here x 12…760, y 165…589; the chat sidebar ends at x 128, a 187-unit brightness step);
2. drop the browser tab strip (y 166…210) and the chat list (x < 128);
3. the remainder is 634×380 = ratio 1.668 against the target box 1280×648 = 1.975, so ~59 source rows
   must go. **Take them from the bottom**, because that band is where the plates already sit; the top
   rows carry the slide heading.

Result: `crop=634:321:128:210` → `scale=1280:648`, distortion 0.012 %.

Resampling: `deblock,scale=…:flags=lanczos+accurate_rnd+full_chroma_inp+full_chroma_int,
unsharp=5:5:1.0:5:5:0.0`. Keep `unsharp` at 1.0 — 1.3 and 1.6 raise measured edge energy 19 % and
32 % but halo the small grey slide text. Chroma sharpening stays 0.

## 3. The plates

Both CTA plates and the caption plate are **1020×51 at x 0**, i.e. flush to the frame's left edge and
ending exactly at the speaker window.

| part | value |
|---|---|
| fill | `#190C30` — the **measured** interior fill of the brand mock (median of the interior pixels, not an assumed hex). The caption plate uses the same value, so the stack reads as one system |
| border | `#BE96FF` 2 px (purple plate), `#7FBFFF` (blue plate), `#493B59` 2 px on three sides for the caption card |
| radius | 11 (the mock's own), not scaled |
| brand note | x 870, separator `#5B4A7E` at x 859 |

**Never upscale the mock artwork to reach 1020.** The mock's pill is 862×43 and its interior is packed
— the widest free gap inside it is 13 px — so scaling it both softens the headline (measured: cap 16 px
at 7.7:1) and leaves nowhere for the brand note. Instead draw the plate and paste the **interior crop**
at native scale: mock `(27, 665, 874, 702)` → 847×37, taken 12 px past the left cap curve and 3 px past
each border row so no border or background pixels come along. Paste at x 3, vertically centred; the
freed ~160 px become the brand column. This keeps the headline at its native 15 px cap and 9.2:1.

### The brand note

The author's rule (2026-12-16): mark that the service is ours with **text in spellings that already
exist in her material**, never a drawn logo — «давай микс 1 и 3» = the domain plus the phrase. So:
`наш сервис` at 12 px / 65 % opacity over `STEREOSAM.RU` at 14 px, in the plate's own ink colour, in a
column shared by every plate. «Не сильно броско» means smaller and semi-transparent, not a different hue.

### Colours for the second (blue) plate

`#0A1230` fill, `#7FBFFF` border, `#FDD400` chip, ink `(214,232,255)`, separators `(47,92,140)`.
Blocks: offer | service-name chip | action | brand note, kegs 23 / 21 / 20, gaps solved so the note
lands in the same column as on the purple plate.

## 4. The caption line (ASS)

Same construction as the accepted 16×9 cut, unchanged since it was approved:

- layer 0 — the whole line in gold `#FFE94A` for the cue window;
- layer 1 — one event per word carrying the **identical string at the identical `\pos`**, every other
  word wrapped in `{\alpha&HFF&}` and the active word in `{\alpha&H00&}{\c&HC15BEA&}`. Identical string
  means the purple word lands exactly on the gold one: no measured x-offsets, no doubled text;
- `\fad(120,120)` on the base layer only (words last 0.08–0.4 s, a fade would start before the word is
  over); no `\k`/`\kf`;
- `WrapStyle: 2` plus manual wrapping by real `PIL.ImageFont` metrics; weight requested through the
  family name `Manrope ExtraBold` with `Bold=0`;
- one line, kegel 40, box 980 px ≈ 47 characters, cue ≤ 5 s.

Clean the ASR positionally (context tuple + index), never by global replace, and print a log so
`NOT FOUND` / `AMBIGUOUS` are visible.

## 5. Motion

### CTA plate gesture (both plates)

Durations are resolution-independent, distances scale with the plate width.

```
IN 0.55 · PRESS 0.30 · RELEASE 0.30 · HOP 0.84 · BEAT 1.20 · HOP 0.84 · READ ~10.4 · OUT 0.50
RISE 36 px · PRESS_TO ×1.030 · HOPS (15.8, 4.7) and (12.6, 3.8) · FADE_IN 0.38 · FADE_OUT 0.42
```

The plate rises from **behind the caption plate** — see §6. Two decaying hops, a beat, then a long
still pause to read.

### Service announcement popup

Full-bleed over the screencast only (1248×616 card at 16,16 on a 1280×648 canvas):

```
drop −110 px (0.50 s, ease-out) → press ×1.014 (0.22) → release (0.20) → hop 20 px (0.62)
→ hold → collapse: scale ×0.58 toward the plate slot, +210 px down, alpha (1−u)^1.5 (0.70 s)
```

Text: headline 64 px gold, three body lines 36–42 px, brand note 17/18 px. Then the popup hands over
to the thin plate 0.4 s before it finishes collapsing.

**Celebration layer.** Two independent things, both drawn *under* the text layer:

- confetti: 3 bursts, ~50 particles each, radial velocity 150–560 px/s, gravity 1150 px/s², life
  0.9–1.9 s, 30 % drawn as motion streaks.

**Drawn firework bursts were tried and rejected.** On 2026-12-16 the author asked for «нарисованные
салютики» (7 staggered bursts: 12–16 spokes from 0.34·r to r with ±0.09 rad jitter, a dot at each tip,
a ring at 0.82·r, a white core, expansion `r = r_max·(1−(1−u)²)`), it was built and rendered, and the
same day she rolled it back: «откати последние изменения пусть будет без нарисованных салютиков».
The confetti alone is the accepted celebration layer. The code is still in git history if she wants it
again.

Place bursts only where the card has no text: top strip, side columns, bottom corners.

## 6. Layer order — this is not cosmetic

Bottom to top:

```
screencast → canvas pad → POPUP → CTA plates → caption plate → speaker PiP → ASS subtitles
```

The CTA plates must be composited **under** the caption plate. They share its fill colour and its
rectangle, so sliding *in front* of it is invisible — the author reported «куда пропала анимация
плашки нейрозора» on a render whose pixels were measurably moving. Behind the plate, its top edge
clips the pill and the rise reads as an emergence again; the opaque plate also guarantees a plate can
never cover a caption. The popup sits lowest so the speaker and the captions stay live over it, which
is what the author chose.

Composite in **`yuv444p`** (`format=yuva444p` on every overlay branch) and convert to `yuv420p` last.
4:4:4 keeps the alpha plane full-resolution, so rounded corners do not crawl on motion, and it avoids
taking luma through RGB twice. Keep every overlay offset on an even pixel where you can.

## 7. Pipeline

One job folder, one pass per render:

```
plate_lib.py       # draws both CTA plates, prints the measured fill
make_card.py       # caption plate PNG + speaker alpha mask
make_subs.py       # subtitles.ass from transcript.json
make_plaque.py     # CTA plate frame sequences + plaque_manifest.json
make_keywords.py   # popup + second plate frame sequences + keywords_manifest.json
build.py           # one ffmpeg filter graph, audio -c:a copy
verify.py / verify_subs.py
```

`build.py` reads every overlay from the manifests (each entry carries its own canvas), so adding an
animated element means writing a manifest, not editing the graph. It supports `--clip START DUR` for
smoke tests — put the seek **after** the inputs, otherwise PTS reset to zero and the `enable` windows
and the ASS timings no longer match the frames.

Encode: `crf 10`, `preset slow`. Measured against a lossless render of the same chain on identical
windows, crf 15/medium gave MAE 0.487 and 1.161; crf 10/slow gave 0.247 and 0.705. Weight roughly
×1.6.

## 8. Timing: where the CTAs go

Do not pick moments by taste. Grep the transcript for the topic words and offer her the exact
timestamps with their quotes — «плашки нейрозора должны всплывать в подходящие моменты когда спикер
говорит про сайт». In the accepted cut: 45.20 («Вот он сделал сайт.»), 117.76 («…стереосэм точка ру
слэш септики»), and the Keywords popup at 145.80 («вот сервис по ворстату я хочу сделать…»).

## 9. Verification (what the scripts actually assert)

Both verifiers end with `PROBLEMS: none`; anything else is a failed render.

- container parity: size, fps, **decoded frame count**, one audio stream, **audio md5 equal to the
  source** (proves the stream copy);
- the caption plate and the CTA plate measured to the same x-span and the same height, on rendered
  pixels, keyed by `B−R` (26 for the plate fill, 11 for the canvas) rather than by brightness;
- plate geometry from the yellow button plus its insets **read from the master bitmap**, not assumed;
- animation legibility: the first legible entry frame sits ≥ 12 px below the rest position, and no
  button pixel appears below the caption plate's top edge across the whole entry — that pair of checks
  is what proves the occlusion trick still works;
- 0 key pixels outside each appearance window;
- captions: one line, cap height in pixels, ink inside the card, live-purple centre moving across the
  line, contrast ≥ 4.5:1 measured on output pixels, coverage over the whole file;
- the popup: absent before, present inside, gone after, speaker window std unchanged while it is open.

Probe traps that bit this job, so build them in from the start:

- the mock's scissors glyph is the same `#FDD400` as the button — isolate the longest run of dense
  columns (≥ 0.30 × max, merging dips ≤ 8 columns) or the bbox comes out ~400 px wide and 90 px off;
- express legibility thresholds as a fraction of the hold frame's own pixel count, not an absolute;
- keep probe corridors clear of live screen content: retiming the plates moved a probe onto the slide's
  own gold text;
- re-check the master bitmap's mtime — a refactor that returns before `save()` leaves a stale asset
  that silently breaks every derived inset.

## 10. Known limits to state in the delivery message

- the source is 1280×720 at ~590 kbit/s, and only 634×321 of it is real content, so ×2.02 cannot
  recover detail the recording never had;
- the caption card is lighter than the canvas, which costs contrast (19.8 → 13.4:1) — that is the
  price of a plate whose width is actually visible;
- the PiP covers the screen's bottom-right corner;
- the plaque artwork is a JPEG cut, so its headline cap is ~15 px; bigger needs a PNG/SVG export from
  the author's layout file.
