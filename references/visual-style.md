# STEREO AI — Visual Style Guide (chalkboard hand-drawn infographic)

This is the single source of truth for how added graphics look. Do not invent another style.

## 1. Concept

Graphics look like **chalk drawings on a dark blackboard**: clean, modern Manrope typography paired with slightly wobbly hand-drawn lines, doodled icons and arrows. Calm, minimal, readable at a glance. Graphics are drawn *on top of the existing video*. A low-value screencast may be covered by a graphite panel under `SKILL.md` §4.1, while the speaker and subtitles stay visible.

Principles: contrast, few words, one idea per scene, hand-drawn character, generous empty space.

## 2. Colours

| Role | Hex | Use |
|---|---|---|
| Board | `#1D1D1A` | background tone; may cover only an unhelpful screencast region, never replace the full frame |
| Chalk white | `#EAEAE5` | main text, icons, arrows, frames |
| Chalk gold | `#EEB255` | heading accents ("№1", "VPN"), underlines, key words, warning triangle |
| Chalk coral | `#E8665A` | negation: crosses, struck-through "myth" text, empty/low battery, negative callouts |
| Subtitle plate (already in video) | `#161616` | do not recreate |

White is the base, gold the main accent, coral only for "wrong / bad / ban". Never use blue, purple, magenta or orange backgrounds. No gradients.

## 3. Typography

- **Graphics font: Manrope** (see `assets/fonts/README.md`). Use the appropriate weight from 400–800; keep text readable and consistent.
- UPPERCASE, light letter-spacing, single weight (do not fake bold).
- Heading: 56–72 px at 1280×720 (scale proportionally for other sizes): one word white, accent word gold.
- Subheading under the heading: 30–36 px, gold, with a hand-drawn underline.
- List items / captions: 30–40 px, white.
- "№1" and similar use the same font, gold.
- Manrope is used for all added graphics and is also the font family specified for existing subtitles.

## 4. Composition and safe areas (fractions of the frame)

- **Speaker window:** bottom-left, roughly x 0.02–0.25, y 0.62–0.93. Never cover it.
- **Subtitles (already in video):** bottom, roughly x 0.35–0.91, y 0.78–0.97. Never cover, duplicate or restyle them.
- **Graphics zone:** x 0.05–0.95, y 0.04–0.74. Usually centred horizontally. Heading at the top of the zone, content below.
- Keep ≥ 0.04 margin to the frame edge. At most one main block plus one small accent per scene.
- Vary layouts between scenes (centred list, left-aligned list, horizontal chain, single icon).
- These positions are measured on the reference video. Always check the real video's contact sheet and adjust.
- In conference recordings, recompose the speaker area so only StereoSam's camera
  tile stays visible. Measure its current bounds; cover other participant tiles
  and give the chalk layer a stable region that does not overlap his window.

## 5. Drawing language

- Lines: 3–4 px at 1280×720, round caps, slightly irregular (gentle bezier wobble; avoid perfect rectangles).
- Frames: rounded rectangles with a rough chalk outline, white 2–3 px.
- Heading underline: one wavy line, gold.
- Arrows: hand-drawn curved arrows with small open heads, white.
- Icons: outline only, 2.5–3 px stroke, chalk white (gold for warnings). Seen in the channel: open book, map pin, shield, warning triangle, documents, eye, cross (coral), battery (coral), flags, quote box.
- Struck-through text: coral line through the phrase.
- No filled flat shapes, no drop shadows, no glow.

## 6. Scene catalogue (patterns used in the channel's videos)

1. **Reason title + list** — "ПРИЧИНА №N" (white + gold №N), gold subtitle with underline, 2–4 icon+text lines appearing one by one.
2. **Reason title + single icon + one line** — e.g. an eye and "ОНИ ВИДЯТ, ЧЕМ ВЫ ЗАНИМАЕТЕСЬ".
3. **Myth** — "МИФ: …" in gold with a coral strike-through, then a short line with a coral ✕.
4. **A → B chain** — 2–3 labelled map pins/icons connected by hand-drawn arrows, small gold captions above (today / tomorrow).
5. **Downgrade** — "OPUS 5.5" struck through → arrow → "OPUS 4.8" in coral.
6. **Meter** — rounded bar with a small filled part and a gold label (scoring, limits, battery).
7. **Dialogue / quote callouts** — one or two rounded rectangles with short text; the negative one with a coral frame.
8. **Summary list with flags** — "МОИ 3 ФЛАГА" with three flag icons and short lines.
9. **Single icon + caption** — open book + "ПЕРЕЧИТАЛ КУЧУ МАТЕРИАЛОВ".

## 7. Animation

- Lines and underlines `draw-on`, left to right.
- Text and icons `fade-in` with a tiny `slide-up`.
- List items appear one by one in sync with the speech (`stagger`), never all at once.
- Struck-through effect: text first, then the line draws across.
- Enter 0.3–0.6 s, exit `fade-out` 0.3–0.5 s. Nothing bounces or spins.
- Keep a scene on screen only while it is being talked about; do not leave graphics hanging over quiet parts.
- For a compound diagram, prefer a stationary fade or centred scale when a wipe
  would expose disconnected fragments that look shifted. Check the rendered
  entrance and exit positions, as well as the steady frame.

### What the renderer actually implements

The default vocabulary above covers most of a scene. The compositor can also do these —
use them as accents, not as the base style (`scripts/README.md` has the exact behaviour):

- Entrances: `slide-left`, `slide-right`, `drop-in`, `zoom-in`, `pop-in`, `wipe-up`,
  `wipe-down`, `wipe-center`.
- Exits: `slide-out-down`, `slide-out-up`, `slide-out-left`, `zoom-out`, `wipe-out-left`.
- Not implemented: blur-in, rotation, per-word or per-line motion inside one element,
  true path-by-path stroke tracing. Never promise them.
- `pop-in` overshoots the final size by a few percent before settling. That is the only
  place a spring-like feel is allowed: one hard accent (a warning, a punchline), never a
  whole scene, so the video still reads as calm chalk rather than a bounce animation.

The approved 8-bit CTA plaques in `references/examples/models-8bit-720/` are a scoped
exception: their press and repeated short bounces are part of the accepted design.
The chalk scenes around them keep the calmer motion described above.

### Do not repeat the same movement

The same trick on every element makes a video monotonous. Keep several entrances and exits
in play and choose them by what the element does, not by habit:

| Role of the element | Movement |
|---|---|
| Ordinary explanatory card | `slide-up`, `slide-left`, `drop-in` |
| Element arrives from the side of the screen | `slide-left`, `slide-right` |
| Sharp accent, warning, risk | `drop-in`, `pop-in`, `zoom-in` |
| Section title, table of contents | `draw-on`, `wipe-center`, `wipe-down` |
| List, enumeration | `stagger` between separate elements |
| Quote, key phrase | `scale-in`, `fade-in` |
| Element leaves | `fade-out`, `slide-out-down`, `wipe-out-left`, `zoom-out` |

Neighbouring elements should enter differently unless the repetition itself carries meaning
(a series of three model cards legitimately comes in the same way). `draw-on` and `wipe-*`
run per pixel and are the slowest presets — keep them for places where the reveal earns it.

## 8. Consistency

All scenes of one video use the same font, line width, palette and icon style. Variety comes from layout, not from changing the look.
