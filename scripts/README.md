# STEREO AI renderer

`render.py` creates visual overlays from `animation-plan.json` and composites them over an already-cleaned video.
It limits each input decoder and the complex filtergraph to one worker thread so dense plans can open many independent PNG overlays without exhausting system threads.

## It does

- validates the plan against `schemas/animation-plan.schema.json`;
- validates template IDs and fields using `templates/catalog.json` and each template's `template.json`;
- renders template SVG, project SVG, and image assets into transparent PNG overlays;
- applies the entrance presets `fade-in`, `slide-up`, `slide-left`, `slide-right`, `drop-in`, `scale-in`, `zoom-in`, `pop-in`, `draw-on`, `wipe-up`, `wipe-down`, `wipe-center`, `stagger`, and the exit presets `fade-out`, `slide-out-down`, `slide-out-up`, `slide-out-left`, `zoom-out`, `wipe-out-left`;
- overlays elements by `z_index`;
- re-encodes the video stream and stream-copies the original audio stream;
- checks output dimensions, duration, and audio-stream count.

## It does not

- cut or reorder the source video;
- change speed or resolution;
- process blur or privacy information;
- modify or re-encode audio;
- generate the animation plan. The AI agent running the skill prepares the plan; this script executes it.

## Requirements

- Python 3.10 or later
- FFmpeg and FFprobe available on PATH
- Python packages in `requirements.txt`
- Manrope from `assets/fonts/README.md` installed on the render machine; it is required for all added graphics.

Install packages:

```bash
python3 -m pip install -r scripts/requirements.txt
# Windows: py -m pip install -r scripts/requirements.txt
```

On Windows, CairoSVG may need a separate Cairo runtime (for example, through a GTK bundle) and build tools. Its official installation guide explicitly notes this Windows prerequisite. If `pip install CairoSVG` fails with a missing Cairo DLL, install a compatible Cairo/GTK runtime, add its `bin` directory to PATH, then retry. Documentation: https://cairosvg.org/documentation/ .

Check FFmpeg:

```bash
ffmpeg -version
ffprobe -version
```

## Run

Run from the root of the `stereo-animation` skill folder:

```bash
python3 scripts/render.py --plan "PATH_TO_JOB/animation-plan.json" --library . --output "PATH_TO_JOB/stereo-animation.mp4"
# Windows: py scripts/render.py --plan "PATH_TO_JOB/animation-plan.json" --library . --output "PATH_TO_JOB/stereo-animation.mp4"
```

The `source_video` in the plan is resolved relative to the plan file unless an absolute path is supplied. `generated_assets/...` paths are also resolved relative to the folder containing `animation-plan.json`.

Test validation without starting a render:

```bash
python3 scripts/render.py --plan "PATH_TO_JOB/animation-plan.json" --library . --dry-run
# Windows: py scripts/render.py --plan "PATH_TO_JOB/animation-plan.json" --library . --dry-run
```

## Quality gates

Alongside schema validation the renderer prints a coverage line and warns on the
things a valid plan can still get wrong (they mirror `SKILL.md` hard rules 9 and 10):

- `Покрытие графикой: X с из Y с (Z%)` plus the list of uncovered intervals — a gap
  longer than `MAX_EMPTY_GAP_SECONDS` (0.4 s) or total coverage below 90% triggers a
  review warning. Judge graphic-led scenes against those limits; real screencast action
  may justify a lower full-video figure, as in the approved models video (81.6%).
- `элемент … стоит на полной непрозрачности N с` — an element whose window is shorter than
  `enter_duration + exit_duration + 0.5 s` never reaches a readable dwell. The window used is
  the effective one, after the resolved `stagger` delay.
- `шаблон … сжат до N от проектного размера` — a `template` whose artwork is contain-fitted
  into `placement` below 0.80 of its design size. Its text then renders smaller than typical
  burned-in captions; enlarge the box or draw a `custom_svg` at real frame pixels.

All three are warnings on stderr, not errors: a deliberately sparse video is a legitimate
choice, but it has to be an intentional one. The constants live at the top of `render.py`.

The dry run also prints the count of new graphic entrances, entrances in the first
eight seconds, and the longest interval without a new entrance. Compare these with
the speech and `references/quality-standard.md`. A long-held image can pass the
coverage gate while leaving the video visually static.

Because a failed render writes nothing, always capture the exit code and delete the previous
output before re-rendering — otherwise the checks below run against a stale file.

## Animation behavior

Entrance:

- `fade-in`: alpha fade at the start of the element.
- `slide-up`: fades in while moving up 72 px into its final position.
- `slide-left`: fades in while moving 96 px left into position (enters from the right).
- `slide-right`: fades in while moving 96 px right into position (enters from the left).
- `drop-in`: fades in while falling 72 px from above.
- `scale-in`: fades in while scaling from 90% to 100%.
- `zoom-in`: fades in while settling from 115% to 100%.
- `pop-in`: fades in with a back-out overshoot past 100%, then settles.
- `draw-on`: generic left-to-right reveal of the graphic (not path-by-path stroke tracing).
- `wipe-up`: reveals bottom-to-top. `wipe-down`: reveals top-to-bottom. `wipe-center`: reveals outward from the vertical centre line.
- `stagger`: applies a per-element start delay based on its order in the scene and `stagger_seconds`. Use separate plan elements in one scene for sequential reveal; a single composite template is not split into internal layers by v1.

Exit:

- `fade-out`: alpha fade at the end of the element (the default when no exit preset is given).
- `slide-out-down`, `slide-out-up`, `slide-out-left`: leaves under its own motion, no alpha ramp.
- `zoom-out`: grows to 110% while fading.
- `wipe-out-left`: erases left-to-right.

Travel presets move the overlay with `overlay` x/y expressions; mask presets (`draw-on`, `wipe-*`) run per-pixel `geq`, which is the slowest path in the compositor — the cost scales with the element's area and duration. Not implemented: blur-in, rotation, per-word or per-line animation inside one element, stroke tracing.

Template elements are designed on the full-frame canvas. They may optionally use normalized `placement` coordinates (0–1) from the plan; this proportionally fits the visible artwork into that region. Custom SVG and image elements require `placement`.

## Important audio note

The audio stream is mapped from the source and copied with `-c:a copy`; it is not processed or re-encoded. If the source audio codec cannot be muxed into MP4, FFmpeg will report an error rather than silently re-encode the audio.

## Approved horizontal end-screen

After the animation and subtitle steps, append the approved social background:

```bash
python3 scripts/append_end_screen.py job/animated.mp4 job/with-end-screen.mp4
```

This separate FFmpeg pass preserves the original frames through their last
frame, crossfades from a 0.5-second hold of that frame, then shows
`assets/end-screen/horizontal-social.png` fully for 7 seconds. It copies the
source audio stream without adding audio. The output is 7.5 seconds longer.
The script accepts horizontal video only and refuses to overwrite files.
