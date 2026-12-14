---
name: stereo-animation
description: Visually enhances an already-cleaned STEREO AI video with branded motion graphics, animated typography, diagrams, cards and illustrations. Use when the task is to add visual design to a finished video without changing its cuts, blur or audio.
---

# STEREO AI — Visual Animation Skill

## Purpose

Apply the STEREO AI visual identity to a video that has already been cleaned, cut and privacy-blurred by the existing workflow.

This skill is responsible only for the additional visual layer: section titles, key phrases, diagrams, comparison cards, information cards, statistics, warnings, illustrations and supported animations.

**Do not re-edit the source video.** Preserve its frame order, duration, resolution, frame rate, existing blur and original audio. Do not cut, trim, reorder, speed-change, blur, denoise, replace or otherwise process the source audio. The renderer re-encodes the video stream to composite graphics but copies the source audio stream without re-encoding.

## Required project resources

Before processing a video, read these files from the skill root:

1. `references/visual-style.md` — approved visual identity, typography, colors and composition.
2. `references/directing-rules.md` — editorial decisions, transcript priority, creative freedom, timing and library growth rules.
3. `templates/README.md` and `templates/catalog.json` — available templates and their IDs.
4. The `template.json` for each selected template — required fields, limits and supported animations.
5. `scripts/README.md` — renderer requirements, supported features and limitations.

The skill root is the directory containing this `SKILL.md`. Resolve all skill resource paths relative to that directory. Do not assume a fixed absolute path.

## Scope and input assumptions

- Input is one already-cleaned, already-blurred video.
- Existing cuts and speaker layout are final.
- The video may already contain subtitles, captions or screen graphics. Inspect the current video and do not duplicate them unnecessarily.
- A transcript may already exist from the preceding workflow.
- The skill may add a visual layer but must not change the underlying editorial cut.

If multiple candidate input videos exist and the requested one is not clear, ask which file to use. Never select a file by guessing.

## Workflow

### 1. Prepare an isolated job folder

Create a separate job folder outside the Git repository, for example:

```text
stereo-animation-jobs/<job-id>/
  input.mp4
  transcript.srt             # only if it exists or must be generated
  animation-plan.json
  generated_assets/
  stereo-animation-final.mp4
  report.md
```

Use the actual input filename; do not rename or overwrite the user's source file. Keep video files, transcripts, generated frames, plans and final renders out of the public GitHub repository. Do not commit project-specific or confidential material.

### 2. Inspect the actual cleaned video

Use FFprobe or an equivalent reliable method to read the current file's:

- duration;
- width and height;
- frame rate;
- available audio streams.

Use those exact values in `animation-plan.json`. Do not copy metadata or timestamps from another project or from the original uncut recording.

Inspect representative frames throughout the video to understand the speaker position, screen content, existing text and free areas. Use frame sampling or contact sheets where helpful. Do not infer the composition from a single opening frame.

### 3. Find and use the transcript

Always look for an existing transcript for this exact cleaned video before starting transcription. Check the job folder and outputs from the preceding video-processing workflow. Common formats include SRT, VTT, JSON and timestamped text.

- If a suitable transcript exists, use it. Do not transcribe the same video again just to create a duplicate.
- Verify that its wording and timestamps correspond to the current cleaned video.
- If cuts were made after the transcript was generated, do not blindly reuse pre-cut timestamps. Re-align the transcript using available evidence or obtain a timestamped transcript for the cleaned version.
- Generate a new transcript only when no usable transcript for the current video exists.
- If no transcription capability is available, do not invent dialogue or timestamps. State the limitation and do not create a timing-dependent plan based on guesses.

Record the transcript path and whether it was `existing` or `generated` in the plan metadata. The transcript timing reference must be `cleaned_video`.

### 4. Analyse and direct the visual treatment

Follow `references/directing-rules.md` in full.

Analyse the whole content, group related speech into meaningful visual episodes and choose graphics based on what helps the viewer understand. Do not add a graphic for every sentence. Vary visually active sections with calmer sections where the speaker and existing content remain dominant.

Use high creative freedom within the approved STEREO AI visual identity:

1. Use a matching library template when it is a good fit.
2. Adapt its text, number of items, placement and composition where possible.
3. Create original SVG compositions, diagrams or illustrations when the library does not offer a good solution.
4. Use supplied screenshots or authentic reference images for real products. Never invent a screenshot, UI, product logo, quote, figure or factual claim. Clearly schematic illustrations are acceptable when authentic source material is unavailable.

Do not force all eight template categories into every video. Use only visual elements that support the spoken content.

### 5. Create `animation-plan.json`

Create a new plan for each job. The plan describes only new visual overlays; it does not describe cuts or edits to the source video.

The authoritative format is `schemas/animation-plan.schema.json`. Read it before creating the plan and validate the final JSON against it.

Required structure:

- `schema_version`: use the version required by the schema.
- `project`: actual source path, duration, width, height, FPS, `preserve_source_audio: true`, and transcript metadata.
- `scenes`: meaningful episodes with their own start/end time, purpose and one or more visual elements.

Supported element kinds in renderer v1:

- `template`: an existing `template_id` from `templates/catalog.json`, with the exact fields listed in that template's `template.json`. Optional `placement` can reposition/scale the full template artwork.
- `custom_svg`: a project-specific SVG at `generated_assets/...svg`, with a description and required normalized `placement`.
- `image`: a project-specific PNG/JPG/JPEG/WEBP at `generated_assets/...`, with a description, required normalized `placement` and `fit` (`contain` or `cover`).

For every scene and visual element, use timestamps from the current cleaned video. Element times must fall inside their parent scene and within the video duration. Do not copy example timestamps from this document or a previous job.

For `placement`, use normalized frame coordinates between 0 and 1: `x`, `y`, `width`, `height`. Check that the planned element does not cover the speaker, important UI content, existing captions or other essential information.

Custom SVG files must be self-contained. Do not use remote URLs, external file references, scripts, event handlers, `<foreignObject>`, `<iframe>`, `<object>` or `<embed>`. Inline vector icon paths directly into the SVG. If a separate raster image is needed, add it as its own `image` element in the plan.

Use only animation presets supported by the schema and by the selected template's metadata. Renderer v1 supports:

Entrance:

- `fade-in` — alpha ramp only;
- `slide-up` — rises into place while fading;
- `slide-left` — enters from the right and moves left into place;
- `slide-right` — enters from the left and moves right into place;
- `drop-in` — falls into place from above;
- `scale-in` — grows from 90% to 100%;
- `zoom-in` — settles down from 115% to 100% (push feel);
- `pop-in` — overshoots past 100% and settles (back-out easing);
- `draw-on` — a left-to-right reveal, not true path-by-path stroke tracing;
- `wipe-up` — reveals bottom-to-top;
- `wipe-down` — reveals top-to-bottom;
- `wipe-center` — reveals outward from the vertical centre line;
- `stagger` — staggered delays between separate plan elements, not automatic animation of internal parts of one composite template.

Exit:

- `fade-out`;
- `slide-out-down`, `slide-out-up`, `slide-out-left` — leaves under its own motion;
- `zoom-out` — grows slightly while fading;
- `wipe-out-left` — erases left-to-right.

Vary the motion. Do not dress a whole video in one or two presets: pick the movement per element from what the element does (a warning may drop in, a running list may slide from the side, a section title may wipe open, a quote may pop), and keep consecutive elements on different entrances unless the repetition is itself the point. `wipe-*` and `draw-on` run per-pixel `geq` and are the slowest presets — reach for them where a reveal earns its cost, not everywhere.

Do not describe or request unsupported effects as though they are implemented. If a desired effect is unavailable, choose the closest supported treatment or keep the element static. There is no blur-in, no rotation, no per-word or per-line animation inside one element, and no path-by-path stroke tracing.

Renderer v1 does not provide a full automatic word-by-word subtitle generator. Do not claim that full dynamic captions have been generated unless a dedicated caption workflow is actually available. Existing subtitles should be preserved and not duplicated; key phrases can be added as designed visual elements when useful.

### 6. Validate before rendering

Run a dry run from the skill root:

```powershell
py scripts/render.py --plan "PATH_TO_JOB/animation-plan.json" --library . --dry-run
```

On systems where `py` is not available, use `python` or `python3`.

Resolve every validation error before the real render. Confirm:

- the JSON passes `schemas/animation-plan.schema.json`;
- every `template_id` exists in `templates/catalog.json`;
- each template's `data` contains required fields and no unsupported fields;
- custom asset paths exist inside the job folder and use the permitted relative path format;
- all scene and element timestamps are valid;
- the source video's metadata matches the plan.

### 7. Render the visual layer

Run from the skill root:

```powershell
py scripts/render.py --plan "PATH_TO_JOB/animation-plan.json" --library . --output "PATH_TO_JOB/stereo-animation-final.mp4"
```

The plan's `project.source_video` is resolved relative to the plan file unless it is an absolute path. Project asset paths such as `generated_assets/diagram.svg` are also resolved relative to the plan file's folder.

Do not set the output path to the same file as the source. Keep the original video unchanged. Use the renderer's default H.264 settings unless there is a specific reason to adjust encoding parameters.

If the renderer or a dependency is unavailable, inspect `scripts/README.md`. Do not silently substitute another process or claim a render was completed when it was not. On Windows, CairoSVG may require an additional Cairo/GTK runtime; report this clearly if that dependency prevents rendering.

### 8. Review and correct the result

Technical validation by the renderer is necessary but not sufficient. Inspect the rendered video or representative frames, especially around every overlay's entrance, exit and any scene with multiple elements.

Check:

- graphics are relevant to the speech;
- typography follows `visual-style.md` and Russian text renders correctly;
- no text or artwork is clipped;
- overlays do not cover the speaker, important screen content or existing captions;
- multiple elements do not collide or compete for attention;
- every overlay appears and disappears at the intended time;
- the source cut sequence, resolution, duration, frame rate and original audio stream are retained.

If an issue is found, edit the plan or generated asset and render again. Do not claim visual review if only the command output was inspected. If visual inspection is unavailable, state that only technical checks were completed.

### 9. Grow the template library safely

Create new assets first inside the current job's `generated_assets/` folder. After a successful render and visual review, automatically promote only the best reusable elements to the permanent library when all these conditions are met:

- the element solves a reusable visual task;
- its content can be parameterized rather than remaining tied to one video's exact text, number or screenshot;
- it follows `references/visual-style.md`;
- it rendered and reviewed successfully;
- an equivalent template does not already exist.

To promote a reusable composition:

1. Create a new, uniquely named folder in the most suitable category under `templates/`.
2. Add `template.svg` and `template.json` with the parameter fields, limits, canvas, purpose and supported animations.
3. Add a new entry to `templates/catalog.json`.
4. Update category counts or catalog metadata if applicable.
5. Never overwrite an existing template or its ID. Use a new version or identifier.
6. Keep required third-party license notices. Do not add confidential screenshots, client-specific graphics or non-reusable assets to the permanent library.

Do not store project-specific assets in the skill repository. The job folder remains separate from the GitHub clone.

### 10. Deliverables

Save the final MP4 and a concise `report.md` in the job folder. The report should state:

- input and output filenames;
- transcript used and whether it was existing or generated;
- number and kinds of visual elements rendered;
- technical checks completed;
- whether visual inspection was completed;
- any limitations or unresolved issues.

Keep `animation-plan.json` and project-specific generated assets with the job files for reproducibility. Do not put these files in the public skill repository.

## Resource map

- `references/visual-style.md` — visual identity.
- `references/directing-rules.md` — content analysis and visual directing.
- `assets/design-tokens/stereo-style.json` — machine-readable design tokens.
- `assets/icons/` — original and curated icons; retain Tabler's MIT license notice when redistributing those icons.
- `templates/catalog.json` — template registry.
- `templates/<category>/<template-id>/template.json` — template parameters and supported animations.
- `templates/_shared/` — reusable SVG components and motion presets.
- `schemas/animation-plan.schema.json` — authoritative plan contract.
- `scripts/render.py` — renderer executable.
- `scripts/README.md` — dependencies, platform notes and CLI details.

## Operating principles

- Be autonomous about design decisions; do not ask the user to approve every title, graphic or animation.
- Never invent missing content, timestamps, product interfaces or factual claims.
- Never change the cleaned source video beyond overlay compositing.
- Preserve the original audio stream.
- Prefer a clear, relevant visual explanation over decorative motion.
- Report what was actually executed and checked; do not overstate completion.
