# `air-reel-720` — worked scripts behind the accepted air-reel layout

These are the scripts that produced the reel the author approved on 2026-12-16
(`stereo-animation-jobs/job-komponent-dlya-ii-2026-12-15`, 13 revisions). They are kept here as the
reference implementation of `references/air-reel-layout.md` — read that page first, it explains the
numbers; this folder is the code that produces them.

## Files

| file | what it does |
|---|---|
| `plate_lib.py` | draws the two CTA plates (1020×51): the mock's interior pasted at native scale into a drawn plate, plus the shared «наш сервис / STEREOSAM.RU» column. Prints the fill colour it measures from the mock |
| `make_card.py` | the caption plate PNG and the speaker window's rounded-corner alpha mask |
| `make_subs.py` | `subtitles.ass` from `transcript.json` — two-layer live-word highlight, manual wrapping by real font metrics, positional ASR corrections |
| `make_plaque.py` | the CTA plate's frame sequences (rise → press → two hops → beat → read → leave) and `plaque_manifest.json`. Asserts the plate box equals `strip.png` and that the entry dip stays clear of the caption ink |
| `make_keywords.py` | the full-screen announcement (drop → press → hop → confetti + drawn fireworks → collapse) and the thin blue plate it collapses into, plus `keywords_manifest.json` |
| `build.py` | one ffmpeg filter graph: screencast crop/upscale → pad → popup → CTA plates → caption plate → speaker → ASS → `yuv420p`. Reads every overlay from the manifests, audio stream-copied |
| `verify.py`, `verify_subs.py` | the pixel probes listed in `air-reel-layout.md` §9. Both must end with `PROBLEMS: none` |

## Reusing them on another video

1. Copy the folder into the new job directory.
2. Change the constants at the top of each file: `JOB`, `SRC`/`MAKET`, and the measured geometry —
   `crop=634:321:128:210` and `scale=1280:648` in `build.py`, `SW,SH,SX,SY` in `make_card.py`.
   **Re-measure them on the new source** (§2 of the reference page); do not carry them over.
3. Re-time the overlays from the new transcript (§8): `APPEARANCES` in `make_plaque.py`,
   `POP_START/POP_END` and `PILL_START/PILL_END` in `make_keywords.py`.
4. Re-run `make_subs.py`'s `WORD_FIX` / `LOWER` / `SPLIT` list against the new ASR output — those
   entries are specific to this recording.
5. Re-check the probe corridors in `verify.py` (`ROI`, `PLATE`, `INK_TOP`, `EMPTY`) against the new
   layout, then run in order:

```
make_card.py → make_subs.py → make_plaque.py → make_keywords.py → build.py → verify.py → verify_subs.py
```

`build.py --clip START DUR` renders a short window for a smoke test; the seek is applied after the
inputs on purpose, because an input-side `-ss` resets PTS and then the overlays' `enable` windows and
the ASS timings no longer match the frames.

## What is deliberately not here

No `animation-plan.json` schema change and nothing in `scripts/render.py`: this mode re-composes the
frame, which the renderer is not allowed to do. The plan file stays in the job folder as the record of
the graphic layer.
