# stereo-animation — STEREO AI Visual Animation Skill

A reusable Agent Skill for adding STEREO AI visual design and motion graphics to an already-cleaned and privacy-blurred video.

The package includes the main `SKILL.md`, visual and directing references, editable SVG templates, a curated icon set, a JSON Schema for per-video animation plans, and a Python/FFmpeg renderer.

## What it does

- Analyses the content of an already-cleaned video.
- Uses an existing timestamped transcript when available; creates one only when there is no usable transcript for the current cleaned video.
- Plans visual scenes and dynamic timestamps for each new video.
- Uses or adapts library templates and can create new SVG/image overlays.
- Renders the overlays over the source video.
- Preserves the source frame sequence, duration, dimensions, frame rate and original audio stream.
- Performs technical checks and requires visual review of the rendered result.
- Does not provide a full automatic word-by-word subtitle generator in renderer v1.

## What it does not do

- Cut, trim, reorder or speed-change the source video.
- Add or change blur or privacy redactions.
- Process, replace or re-encode the audio.
- Generate unsupported animation effects or claim that a feature exists when the renderer does not implement it.

## Repository structure

```text
stereo-animation/
├── SKILL.md
├── README.md
├── references/
├── assets/
├── templates/
├── schemas/
└── scripts/
```

## Publish to GitHub

1. Create a repository named `stereo-animation`.
2. Upload the **contents** of this folder to the repository root, so `SKILL.md` is at the top level (not buried in another nested `stereo-animation/` folder).
3. Keep the repository free of source videos, transcripts, job folders, generated project assets and other confidential material.
4. The repository intentionally excludes user-provided reference images. The approved visual rules are documented in `references/visual-style.md` and `assets/design-tokens/stereo-style.json`.
5. After publishing, give Kimi the repository URL and ask it to download the repository, inspect `SKILL.md`, install the dependencies in its available workspace, and verify that it can access the video files and execute the renderer.

If the repository is private, Kimi's environment must have authorized GitHub access. A URL alone does not grant access to a private repository.

## Runtime requirements

- Python 3.10 or later.
- FFmpeg and FFprobe available on `PATH`.
- Python dependencies in `scripts/requirements.txt`.
- Manrope installed on the render machine; see `assets/fonts/README.md`.
- On Windows, CairoSVG may require a compatible Cairo/GTK runtime; see `scripts/README.md`.

Install Python dependencies in an isolated virtual environment where possible:

```powershell
py -m venv .venv
.venv\Scripts\activate
py -m pip install -r scripts/requirements.txt
```

Check FFmpeg:

```powershell
ffmpeg -version
ffprobe -version
```

## Run the renderer

Create an isolated job folder outside the Git repository. Put the cleaned source video, transcript (if available), `animation-plan.json` and `generated_assets/` there.

Validate the plan:

```powershell
py scripts/render.py --plan "PATH_TO_JOB/animation-plan.json" --library . --dry-run
```

Render:

```powershell
py scripts/render.py --plan "PATH_TO_JOB/animation-plan.json" --library . --output "PATH_TO_JOB/stereo-animation-final.mp4"
```

See `scripts/README.md` for the supported plan structure, animation behavior and limitations.

## Current renderer limitations

Renderer v1 is a focused compositor, not a full nonlinear video editor. It supports template, SVG and image overlays with the animation presets documented in `scripts/README.md`. `draw-on` is a left-to-right reveal rather than path-by-path stroke tracing. `stagger` delays separate plan elements; it does not animate internal layers of a single template independently. Visual review remains necessary after technical checks.
