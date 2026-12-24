# stereo-animation — STEREO AI Visual Animation Skill

An Agent Skill that draws a chalkboard-style animated infographic layer (titles, lists, arrows, myth/fact cards, icons) **on top of an already-cleaned video**. The speaker, subtitles, cuts, blur and audio of the source stay untouched.

## What it does

- Analyses the content of an already-cleaned video and its transcript.
- Plans scenes with timestamps for each new video.
- Uses/adapts library templates or draws custom SVG in the same chalk style.
- Renders the overlays over the source video with `scripts/render.py`.
- Keeps duration, resolution, FPS and original audio.
- Checks whether a screencast explains the speech. A generic or idle screen can be
  covered by a graphite panel so the space serves a chalk diagram instead.
- Checks the opening and each return to a shared screen, and crops unused fields
  around a useful demonstration without distorting it or hiding relevant UI.
- In conference recordings, keeps only StereoSam's camera tile visible. Asks
  which CTA plaques each new video needs, unless the author already specified them.

## What it does not do

- Create subtitles or replace the whole frame with a new background. A graphite
  panel is allowed only over a low-value screencast, with speaker and captions kept.
- Cut, trim, reorder or re-time the video; add blur; touch the audio.
- Change the aspect ratio.

## Requirements

- Python 3.10+, FFmpeg and FFprobe on PATH
- `pip install -r scripts/requirements.txt` (CairoSVG, Pillow, jsonschema)
- The graphics font from `assets/fonts/README.md` installed
- On Windows CairoSVG may need a Cairo/GTK runtime; see `scripts/README.md`

```bash
python3 -m pip install -r scripts/requirements.txt   # Windows: py -m pip ...
ffmpeg -version && ffprobe -version
```

## Run

Create a job folder outside the repository with the cleaned video, transcript (if any), `animation-plan.json` and `generated_assets/`.

```bash
python3 scripts/render.py --plan "JOB/animation-plan.json" --library . --dry-run
python3 scripts/render.py --plan "JOB/animation-plan.json" --library . --output "JOB/stereo-animation-final.mp4"
```

Agents must follow `SKILL.md` (hard rules and checklist). If the environment cannot run the renderer, the agent must stop and report, not improvise.

For **every new video**, read [`references/quality-standard.md`](references/quality-standard.md):
it turns the approved video's visual rhythm into a planning and review process while
choosing the actual content, count and timing from the new recording.

The approved 8-bit CTA treatment from «Сравнение моделей и где взять модели» is documented
in [`references/examples/models-8bit-720/README.md`](references/examples/models-8bit-720/README.md).
It includes the exact copy, timings, extra bounces, longer reading hold, build scripts and
verification values. The selected local result is `stereo-animation-8bit-extended.mp4`.

After the author explicitly approves a final video with no further edits, write
its description in the chat. First suggest products or AI files that fit the video
based on the catalog at `https://stereosam.ru/`, confirm the choices with the author,
and include Telegram, VC, VK and Dzen in every description. Create fresh short UTM
links through the Stereo Articles generator, using one mnemonic slug series per
video (`cl-1`, `cl-2`, `cl-3`, and so on; §12.1 of `SKILL.md`). VC and VK use the
author-confirmed direct URLs without UTM tags; request any
missing official social-channel addresses from the author. §13 covers horizontal
videos with chapters; §14 covers vertical reels with a short hook, a line for the
full video and hashtags. Put Telegram with the opening links and an approved
main-site training link before VC, VK and Dzen in the closing block. No description
file is created. The AI-files link targets the `#library` section on the main site;
§12.1 explains how to preserve that anchor with the UTM short link. After any
description edit, send the complete updated text again so it is ready to paste.

## Limitations of renderer v1

Template, SVG and image overlays. The chalk style uses `fade-in`, `slide-up`, `scale-in`, `draw-on` (left-to-right reveal), `stagger` (delays between separate elements) and `fade-out`; the renderer also implements `slide-left`, `slide-right`, `drop-in`, `zoom-in`, `pop-in`, `wipe-up`, `wipe-down`, `wipe-center` as entrances and `slide-out-down`, `slide-out-up`, `slide-out-left`, `zoom-out`, `wipe-out-left` as exits — details and cost notes in `scripts/README.md`. `draw-on` is a reveal, not path-by-path stroke tracing; `stagger` delays separate plan elements, not internal layers of one template. The mask presets (`draw-on`, `wipe-*`) are computed per pixel and are the slowest path. There is no blur-in, no rotation and no per-word or per-line motion inside one element. No subtitle generation by design. Always review rendered frames after the render.
