---
name: stereo-animation
description: Adds a branded chalkboard-style infographic layer (animated titles, lists, arrows, myth/fact cards, icons) on top of an already-cleaned STEREO AI video. Use when asked to add visual design/animation to a finished video without changing its cuts, blur, subtitles or audio.
---

# STEREO AI — Visual Animation Skill

## 0. HARD RULES (read first, obey always)

1. **The input is a finished video file. The animated portion keeps its timing, dimensions, frame rate, audio, cuts, speaker and subtitles.** Add graphics over that footage. A screencast judged to have no explanatory value may be covered as described in §4.1; unused margins around a valuable screen may be cropped under §4.2. The approved horizontal end-screen in §0.3 is appended afterward.
2. **Never replace the whole video with a new canvas or a "subtitles only" video.** A dark graphite panel may cover only a low-value screencast region under §4.1; keep the speaker and subtitles visible.
3. **Never generate subtitles as part of this animation workflow.** If the source has burned-in captions, do not duplicate, restyle or move them; keep graphics out of their zone. If it has none, leave it without new captions unless the author explicitly requests a separate subtitle step.
4. **Never change the aspect ratio or size.** Use the real width/height from FFprobe. Do not make a vertical (9:16) version of a horizontal video or the reverse.
5. **Use the renderer `scripts/render.py` and the plan format for the chalk graphic layer.** A deterministic FFmpeg base-preparation step for a measured screencast crop under §4.2 is allowed before the renderer. An approved frame-sequence CTA plaque may be composited in a documented job-local FFmpeg pass after it. Append the approved horizontal end-screen with `scripts/append_end_screen.py` (§0.3). Do not substitute MoviePy/OpenCV/other graphic pipelines.
6. **If the environment cannot run the renderer (no Python, FFmpeg, CairoSVG, or the input video is missing) — STOP.** Tell the user exactly what is missing and how to install it. Do not produce a "similar" result by another method and do not claim success.
7. **Never invent content**: no fake screenshots, UI, logos, quotes, numbers or timestamps.
8. **The look is defined by `references/visual-style.md` (chalkboard hand-drawn infographic). Do not pick your own palette, fonts or layout.** No blue backgrounds, no purple cards unless a template says so.

9. **The frame must not sit empty while the video runs.** Compute uncovered intervals and coverage. In graphic-led sections (flat background, slides or subtitle-only drafts), keep every gap ≤ 0.4 s and coverage ≥ 90%; a quiet beat uses one simple element. When a real screencast or speaker action already carries the visual explanation, leave it readable and document longer gaps instead of adding obstructive graphics. Review the full-video coverage figure as a diagnostic, not a universal pass/fail threshold. The approved models video has 81.6% plan coverage across the full recording because the later screencast is allowed to show through; its first 115 seconds of chalk scenes stay continuously covered.
10. **Readability is measured, not assumed.** Before rendering check three numbers: (a) every text element stays at full opacity for ≥ 0.5 s, i.e. its window is ≥ `enter_duration + exit_duration + 0.5`; (b) a `template` scaled into `placement` must not shrink below 0.80 of its design size — below that its text is smaller than the burned-in captions, so draw a `custom_svg` at real frame pixels instead; (c) main chalk text keeps a cap height of ≥ 34 px at the video's own resolution. Verify (c) in rendered pixels, not from the authored font size. Approved small CTA text is handled by the scoped exception below.

When the author explicitly requests new subtitles, make them in a separate step from the existing full-recording transcript. Cover the entire spoken portion, including the final line; leave genuine pauses uncaptioned. The approved subtitle style for a 1280×720 horizontal video is **Manrope SemiBold 34 px, yellow `#FFFF00` letters with a 4 px black `#000000` outline** (the earlier 28 px size increased by 20% and rounded to whole pixels). Scale these dimensions with the video size. Keep captions in one readable line where the lower frame also contains a CTA plaque, and measure the final rendered bounds so the subtitle, plaque and useful screencast do not overlap. Write product and model names in their official Latin spelling, including Claude, ChatGPT/GPT, Qwen, Kimi, Git and GitHub; audit the whole subtitle file for phonetic Cyrillic spellings. Use word times aligned to the original audio: **only the word being spoken is purple `#BE96FF`**, while all other visible words remain yellow; no word stays purple through a pause. Check the highlight on several phrases in the final MP4. This applies only when new subtitles are requested; existing burned-in subtitles remain untouched unless the author asks to change them.

For future subtitle tracks, center the visible letter ink vertically in the measured empty lower band, below both the useful screencast and the lowest CTA position. Check short and long captions on rendered frames; ASS margins alone do not prove centering. In the 1280×720 Hermes/Orca layout the CTA ends near y=653 and the lower band ends at y=720, so aim for an ink center near y=686, with clear space above and below. The selected v8 captions sit slightly lower; use this corrected position on the next video.

If any hard rule conflicts with a user request, say so and ask.

### 0.1 The approved full-frame exception: the air-reel frame rebuild

`references/air-reel-layout.md` documents the layout the author approved for her air recordings
(full-bleed screencast, PiP speaker window, own caption line, CTA plates, service popup). It
**re-composes the frame**, so it conflicts with rules 1, 2, 4 and 5 by design and `scripts/render.py`
cannot produce it; the render goes through a job-local `build.py` instead.

Use this mode **only when the author asks for it** («как в том ролике», «по макету», the same
treatment on another recording) — never because it looked easier. Everything else still binds: same
duration, fps, resolution and audio bytes, rule 7 (no invented facts or logos), rule 10 (measured
readability), and the verification in §9. Worked scripts: `references/examples/air-reel-720/`.

The approved 8-bit CTA variant in `references/examples/models-8bit-720/` has pixel text
smaller than the 34 px chalk-text threshold in rule 10. This is a scoped, visually
reviewed exception for those two CTA plaques; preserve their measured 50 px plate
height, 926/914 px widths, full wording and long reading hold. New chalk text still
must meet rule 10, and a different small-text plaque needs its own readability check.

### 0.1a Обязательный стиль и утверждённые тексты призывных плашек

Указание автора от 26.12.2026 имеет приоритет над прежними вариантами плашек:
все добавляемые сервисные и призывные плашки всегда оформлять в утверждённом
8-битном пиксельном стиле. Использовать готовую плашку из
`references/examples/models-8bit-720/`: пиксельная рамка, тёмная заливка,
жёлтая центральная метка, пиксельный шрифт и значок справа; сохранять
пропорции, подъём, увеличение, оседание и повторные отскоки.
Плашку центрировать по кадру и проверять на всех фазах движения.
Не заменять её обычной гладкой рамкой и не сочинять рекламный текст.

Утверждённые автором тексты:

- Пакет: сначала «Сделай свой первый ИИ-сервис уже сейчас», затем «Ссылка на пакет вайбкодера в описании».
- Инструкции: «Настройте своего ИИ-агента и получайте всегда максимальный результат. Ссылка на файлы инструкций в описании».

Сохранять формулировки. Для читаемости длинный текст можно последовательно
показать смысловыми частями в той же готовой плашке, без уменьшения текста
до нечитаемого размера. Каждую часть выдерживать достаточно для чтения.
Не подменять первую фразу словами «Освойте вайбкодинг».
Эти тексты применять для соответствующих продуктов; выбор плашек для нового
видео по-прежнему уточнять у автора, если он ещё не указан.
Для Shorts сохраняется отдельное правило об отсутствии сервисных плашек.

### 0.1b Утверждённое разнообразие анимаций — 26.12.2026

Автор одобрила визуальные приёмы ролика «Безопасность ИИ» как ориентир для
следующих видео: чередовать разные способы объяснения по смыслу речи.
Не собирать весь ролик из одинаковых трёх карточек, даже если меняются слова
и значки. Использовать рисунок окна браузера, зачёркивание ошибочной мысли,
схему доступа, крупный смысловой значок, диалог, файл с шагами, развилку,
список с флажками и цепочку. Не чередовать их механически: выбор задаёт речь.
Сохранять графитовый фон, светлую меловую графику, золото для акцента,
коралл для ошибок и последовательные появления по репликам.

Проверять стрелки в финальном кадре отдельно: начало и конец привязаны
к нужным объектам, наконечники стоят в свободном промежутке, линии
не пересекают рамки и текст. Особенно проверять диалоги после появления
всех реплик, а также входы и выходы.

Для призывных плашек сначала показывать подводку, затем «ссылка в описании».
Подводку про агента не дробить: «Настройте своего ИИ-агента и получайте
всегда максимальный результат» — единая фраза; следом «Ссылка на файлы
инструкций в описании». В текущем утверждаемом размере плашек высота
60 px вместо 50 px (+20%); шрифт, рамку и внутренности увеличивать
пропорционально. Допускается расширять плашку по ширине свободного кадра,
сохраняя центрирование и запас для увеличения и отскоков.

Сборочные примеры и карта приёмов: `references/examples/ai-safety-varied/README.md`.
Утверждение автором разнообразия не означает автоматического утверждения
новой версии монтажа после дальнейших правок.

### 0.2 Author corrections retained for future videos

The current selected Hermes/Orca reference is /workspace/stereo-animation-jobs/germes-i-orka/stereo-animation-layout-v8.mp4. It is the chosen result for now. Its 67 planned graphic elements over 259.58 seconds, current subtitle height and layout are a reference for what to improve next, not a target to copy without review.

- In comparable horizontal conference recordings, start with the useful screencast at about 75% of frame width. Retain the complete application width and aspect ratio, crop unused fields, keep only StereoSam's camera tile, and close low-value nested calls at the opening and every return. Inspect representative frames: the useful screen must remain readable and no speaker, chalk graphic, CTA or subtitle may cover it. Adjust the percentage if this video's content needs a different measured size.
- Put requested CTA plaques low in the frame, above captions and below the useful screencast where the layout allows it. Preserve the approved long reading hold and extra bounces when that treatment is requested. Measure their full entry, hold, every bounce and exit; no clipping or collision is acceptable.
- Apply the subtitle style and lower-band centering rule above whenever new subtitles are requested. Cover the whole spoken recording, keep official English names in Latin letters, and turn only the currently spoken word purple using audio-aligned word times.
- For the next comparable video, make the animation **at least twice as dense**, preferably three times as dense, as the selected Hermes/Orca v8. Count distinct, speech-timed semantic entrances, excluding persistent background panels, CTA holds and word-by-word subtitle color changes. V8 has about 66 such entrances in 4:19; aim for at least 132 and preferably up to about 198 at similar duration and speech pace (about 31–46 per minute). Scale the count with duration. Build this density from new steps, drawings, labels, arrows, comparisons and conclusions tied to the speech; preserve at least 0.5 seconds of full readability for each text element and never obstruct a useful screen.
- Check all text, lines, arrows, frames and titles across both individual assets and simultaneously visible layers. Keep at least 8 rendered pixels between word ink and line ink in a 1280×720 frame, including entry, exit and bounce frames. Fix every crossing before delivery.

### 0.3 Approved end-screen for every horizontal video

After finishing the animation and any requested subtitles, append the approved
end-screen to **every horizontal video** before presenting it for final review.
Use `assets/end-screen/horizontal-social.png` unchanged as the background for
YouTube's recommended-video elements. This image is an approved fixed asset;
keep its social names and URLs legible and preserve the empty upper center for
the recommendation overlays that will be placed in YouTube Studio at upload.

Run `python3 scripts/append_end_screen.py INPUT.mp4 OUTPUT.mp4`. The script holds
the last source frame during a 0.5-second crossfade into the background, then
shows the complete background for 7 seconds. The resulting video gains 7.5
seconds. Keep the source audio stream byte-identical; the end-screen has no
added music, speech or sound. Preserve the input's dimensions and frame rate,
scale/crop the background without stretching it, and verify the transition,
first full background frame and final frame. Check that the output duration is
the source duration plus 7.5 seconds (within one frame) and that the seven
seconds after the transition contain the complete static background.

The approved worked result is
`/workspace/stereo-animation-jobs/germes-i-orka/stereo-animation-with-end-screen.mp4`
(1280×720, 30 fps, 0.5-second crossfade, 7-second full hold). Preserve the
animation source video and the end-screen image for reproducibility. Add the
actual recommended-video elements in YouTube Studio when publishing; the MP4
contains only their background.

## 1. Required reading (before any work)

Read from the skill root (the folder containing this file):

0. `references/approved-video-references.md` — актуальные видео-образцы меловой анимации и сервисных плашек. Перед сборкой сверь оформление и движение с указанными роликами. Для плашек синий закреплён за «Нейрозором», фиолетовый — за «Вордстатом»; эти правила имеют приоритет над старыми примерами.
1. `references/visual-style.md` — the exact look.
2. `references/directing-rules.md` — what to visualise and when.
2a. `references/quality-standard.md` — mandatory planning and review standard for every new video; the approved models video is the density benchmark, not a fixed timing template.
3. `templates/README.md`, `templates/catalog.json`, and the `template.json` of every template you use.
4. `scripts/README.md` — renderer usage and limits.
5. `schemas/animation-plan.schema.json` — the plan contract.
6. `references/air-reel-layout.md` — only when the job is the air-reel frame rebuild (§0.1).
7. `references/examples/models-8bit-720/README.md` — when the user refers to the approved
   «Сравнение моделей и где взять модели» video or asks for its 8-bit CTA treatment.

Resolve all paths relative to the skill root. Do not assume absolute paths.

## 2. Environment check (do this before anything else)

Run and show the results:

```bash
python3 --version        # Windows: py --version
ffmpeg -version | head -1
ffprobe -version | head -1
python3 -c "import cairosvg, PIL, jsonschema; print('python deps ok')"
fc-list | grep -i "manrope"   # Windows: check installed fonts
```

- Missing Python packages: `python3 -m pip install -r scripts/requirements.txt` (add `--break-system-packages` if pip refuses).
- Missing FFmpeg: STOP and report (rule 6).
- Missing Manrope font: the render would silently use a wrong font, so install the font described in `assets/fonts/README.md` before rendering. If it cannot be installed, STOP and report.

## 3. Prepare a job folder

Outside the Git repository:

```text
stereo-animation-jobs/<job-id>/
  input.mp4                 # the user's cleaned video (a copy or the original path; never overwrite)
  transcript.srt|vtt|json   # if exists or must be generated
  animation-plan.json
  generated_assets/         # custom SVGs/images for this video only
  stereo-animation-final.mp4
```

If several candidate videos exist and it is unclear which one, ask. Do not guess. If there is no video, ask for it (rule 2).

For **horizontal videos**, ask at the start which CTA/service plaques are
needed in this recording, including whether there should be none. Do not add
CTA/service plaques to vertical Shorts. In every Short, show the exact text
`Ссылки в описании` at the bottom for the final four seconds, yellow with a
black outline, clear of existing subtitles and useful screen content. If she already
specified the plaques in the request or earlier in the same job, use that answer
without asking again. Continue inspecting and transcribing while waiting; do not
invent, silently omit or copy plaques from a previous video. Ask for exact copy or
links only when those are needed and cannot be inferred from an approved plaque.
Treat any author-approved variation of this final caption as specific to that
video. Do not turn its wording, arrow, placement or motion into a new default.
The approved Claude reel and its one-off CTA are documented in
`references/examples/claude-site-reel/README.md`.

## 4. Inspect the video

- FFprobe: duration, width, height, FPS, audio streams. Use these exact numbers in the plan.
- Extract a contact sheet (a frame every few seconds) and look at it. Identify: where the speaker window is, where the existing subtitles are, what the screencast actually shows, and which area is free. Do not infer layout or screencast value from the first frame only.
- On screen-share recordings, inspect the **opening and every return to the screen share** separately. A nested conference window, idle desktop or other non-explanatory screen must not be left visible merely because a later screen is useful.
- The area for graphics is normally the upper/central part of the frame. The speaker window (bottom-left) and subtitles (bottom) must stay uncovered.

### 4.1 Check whether the screencast earns its space

For **every video containing a screencast**, compare representative frames throughout
the shot with the transcript. Does the viewer need to read or watch the screen to
understand a step, result, comparison or evidence? If so, keep it visible and place
graphics around it. If it merely shows a generic folder, terminal or idle interface
while the speaker explains a concept, cover that screen region with a `#1D1D1A`
panel and use the space for meaningful chalk animation. Make this decision yourself
from the current video; do not wait for the author to point out an unhelpful screen.

Measure the panel bounds on several frames. Cover the screen region completely,
including its borders, while leaving the speaker, subtitles and any valuable
on-screen information unobscured. Use an `image` or `custom_svg` element in the
normal plan and render with `scripts/render.py`; keep the source dimensions, frame
count and audio. Record the screen-value decision in the plan notes and briefly
explain it when delivering the video.

### 4.2 Crop unused fields around a valuable screencast

For **every screen-share video**, measure the actual content rectangle at several
points, including after layout changes. Check for gray/black bars, browser chrome,
chat lists or other unused fields around the useful screen. Crop those fields and
scale the meaningful content into the available screen area **without distorting
its aspect ratio**. If the target aspect differs, crop only dispensable content;
keep commands, results, labels and relevant UI visible. Do not stretch text or
cut away evidence merely to fill the box. Compare representative frames before
and after the crop. Recheck when the shared application changes.

**Preserve the complete horizontal span of every useful application window.**
Do not pan through a narrow crop that cuts off another visible program, side panel,
tab or control needed to understand the demonstration. Measure all application
windows at the opening and after every switch. When the empty bands are above and
below the share, crop those bands while retaining the full screen width. If the
speaker occupies a separate tile, move that tile farther right within the safe
frame area to give the complete screencast room, then check that the speaker is
never clipped.

When a screen has no explanatory value, cover its measured region with graphite
and place the current chalk scene there until the useful screen appears. Recheck
later returns to nested conference windows or idle interfaces; do not make a
single whole-video decision from the middle of the recording.

If cropping requires a prepared base video, use a job-local FFmpeg script, keep
the original input untouched and stream-copy its audio. Preserve duration, FPS,
frame count, output dimensions, speaker windows and subtitles. Use the prepared
base as `project.source_video` for `scripts/render.py`, while recording the
original source path, crop bounds and time windows in the plan notes and the
preparation script. Keep that base and script for reproducibility. Do not
transcribe the base again when its timeline and audio are identical.

For conference recordings, keep **only the StereoSam camera tile** in the visible
layout. Measure and crop the tile identified as `STEREOSAM.RU`, place it in a
stable speaker window, and cover all other participant tiles. Preserve the
shared screen when it carries useful information and keep the original audio.
If the StereoSam tile cannot be identified, ask rather than guessing who he is.

## 5. Transcript

Look for an existing transcript for this exact cleaned video first (job folder, outputs of the previous workflow: SRT, VTT, JSON, timestamped text).

- Use it if its wording and timestamps match the current cleaned video. If cuts were made after it was created, re-align or get a new one.
- Generate one only if none exists. If you cannot transcribe, say so and stop; do not invent dialogue or timestamps.
- Record in the plan: transcript path, `existing` or `generated`, timing reference `cleaned_video`.
- The animation renderer uses the transcript to time graphics. When the author requests subtitles, create them in the separate subtitle step described above, using this existing transcript and aligned word times.

## 6. Direct the visuals

Follow `references/directing-rules.md`. Short version:

- Group speech into meaningful episodes; one graphic per idea, not per sentence.
- Typical scenes for this channel (catalogue in `visual-style.md` §6): numbered reason title + list, "myth" with struck-through phrase, A → B arrow chain, progress/limit bar, flagged list, short quote/dialogue box, single big icon + caption.
- Alternate busy scenes with quiet ones where only the speaker is visible — but never leave the frame empty (hard rule 9): a quiet beat is one simple element, not a gap.
- Cover graphic-led sections deliberately. Print uncovered intervals from the plan builder; fix any gap above 0.4 s there by splitting a beat into two timed elements, starting the next element earlier, or holding the previous one longer. For real screencasts, inspect and document long gaps before adding anything.
- Give every element enough dwell: window ≥ `enter_duration + exit_duration + 0.5 s`. A card that flashes for 0.17 s at full opacity is unreadable even though the plan validates.
- Use library templates first and adapt them; draw a `custom_svg` in the same chalk style when no template fits. In a narrow or portrait target a full-frame template often has to shrink below the readable limit — measure the contain scale and fall back to `custom_svg` instead of delivering tiny text.
- Real products need real screenshots supplied by the user; otherwise use clearly schematic drawings.

## 7. Write `animation-plan.json`

The format is `schemas/animation-plan.schema.json`. Required: `schema_version`, `project` (real source path, duration, width, height, fps, `preserve_source_audio: true`, transcript info), `scenes` (own start/end, purpose, elements).

Element kinds: `template` (exact fields from its `template.json`, optional `placement`), `custom_svg` (self-contained SVG in `generated_assets/`, required normalized `placement`), `image` (PNG/JPG/WEBP in `generated_assets/`, `placement`, `fit`).

- Times come from the current video; element times lie inside their scene and inside the video.
- `placement` is normalized 0–1 (`x`, `y`, `width`, `height`). Keep every element out of the speaker window and the subtitle zone (`visual-style.md` §4). The schema rejects a negative `x`/`y`, so when you solve placements from measured artwork geometry, clamp them into `0 ≤ x ≤ 1 - width` and re-check the intended centre afterwards — a block whose drawing is off-centre inside its own canvas can silently produce a negative offset.
- Measure the subtitle band of the current file instead of assuming a safe zone: on vertical subtitles-only drafts the burned captions own roughly the lower 0.60–0.76 of the frame, and the renderer will happily draw straight over them.
- Custom SVG: no remote URLs, external files, scripts, event handlers, `foreignObject`, `iframe`, `object`, `embed`. Inline all icons as paths. Fonts by family name only.
- CairoSVG performs no wrapping and no auto-shrink and **silently cuts anything outside the canvas** — both a long `<text>` line and a rough stroke that crosses the edge. Break copy with real font metrics (`PIL.ImageFont` on the installed Manrope TTFs) and assert that the rasterized alpha bbox lies strictly inside the canvas for every generated asset; print the bbox from the asset builder.
- When an overlay group must align with another (a highlight ring around a slot, a badge on a card corner), note that `render.py` maps the SVG canvas origin to `(placement.x * width, placement.y * height)` — the alpha-crop offset cancels out. Publish anchor points from the asset builder and solve placements from them instead of eyeballing coordinates.
- Animations implemented: the chalk default set `fade-in`, `slide-up`, `scale-in`, `draw-on` (left-to-right reveal), `stagger` (delays between separate elements), `fade-out`, plus the accents `slide-left`, `slide-right`, `drop-in`, `zoom-in`, `pop-in`, `wipe-up`, `wipe-down`, `wipe-center` and the exits `slide-out-down`, `slide-out-up`, `slide-out-left`, `zoom-out`, `wipe-out-left`. Nothing else exists — no blur-in, no rotation, no per-word/per-line motion inside one element, no path-by-path stroke tracing. Do not promise anything outside this list.
- Pick the movement per element from what the element does and keep neighbouring elements from repeating the same entrance, unless the repetition itself is the point (`visual-style.md` §7). `pop-in` and `wipe-*` are accents, not the default: the scene must still read as calm chalk. `draw-on` and `wipe-*` run per-pixel `geq` and are the slowest presets.
- For lists and chains, make each item a separate element and use `stagger` so items appear one by one in time with the speech.
- When the author asks for more animation, add distinct, speech-timed entrances
  within long scenes: reveal a new step, label, arrow, comparison or conclusion
  as that idea is spoken. Count these events in the plan and inspect the longest
  static stretches. A held title and one diagram for an entire topic do not
  satisfy a request for denser animation; keep each new element readable and
  clear of the screencast, speaker and other graphics.
- Do not let a complex diagram look broken during its entrance. For several
  disconnected paths, use separate timed elements or a gentle `fade-in`/`scale-in`
  instead of wiping half of the drawing into view. Keep every element's final
  anchor inside its measured safe region.

### 7.1 CTA plaques selected for this video

This subsection applies to horizontal videos only. For vertical Shorts use the
four-second bottom caption from §3, without a CTA/service plaque.

Use the author's answer from §3 to select the plaques and locate them by the
current transcript, not by timecodes from an older video. For the approved
instruction-files and StereoVibe starter-pack plaques, follow
`references/examples/models-8bit-720/README.md`: pixel frame, short settling
motion, two extra hops after pauses and a long still reading hold. Place each
plaque where the spoken idea is related, leave enough time to read, and keep it
clear of the speaker and other text. Other service plaques follow
`references/approved-video-references.md` and their approved colours.

Place every selected plaque wholly inside the interval from **20 seconds after
the start** to **40 seconds before the end**. The entrance must not start before
20 s, and the final exit must finish by `duration - 40 s`. Check the entire
frame sequence, including extra hops, against that window. If the recording is
too short or the requested plaque cannot fit at a meaningful time, ask the author
for an exception instead of silently violating the interval.

If the renderer cannot express an approved plaque's frame-by-frame motion,
generate its frames in the job folder and composite them after the chalk render
with FFmpeg and `-c:a copy`. Record the copy, timing and build command in a
job-local script and plan notes. Check plaque entry, both added hops, full hold,
exit and overlaps in the **final** MP4. Remove intermediate video versions after
the build; keep inputs and assets needed to reproduce the final result.

## 8. Validate, then render

```bash
python3 scripts/render.py --plan "JOB/animation-plan.json" --library . --dry-run
python3 scripts/render.py --plan "JOB/animation-plan.json" --library . --output "JOB/stereo-animation-final.mp4"
```

(Windows: `py` instead of `python3`.) Fix every validation error first. The output must not be the same path as the source.

Run the checks as gates, not as decoration:

- Capture the exit code of `--dry-run` (`echo $?`) and treat any non-zero as a failed render. A plan that fails schema validation writes nothing.
- **Delete the previous output before re-rendering.** Otherwise a failed render leaves the older file in place and every later check silently measures the wrong video.
- After a successful render, compare timestamps: the plan and every asset must be older than the output. If they are not, you verified a stale file.

## 9. Review the real result

Command success is not enough. Extract frames from the **rendered** video at the start, middle and end of each scene and look at them. Check:

- the speaker and original subtitles are intact; valuable footage stays visible,
  and any low-value screencast is covered only in its measured region;
- graphics are inside the free area and nothing is clipped;
- fonts are the ones from `visual-style.md` and Russian text renders correctly;
- graphics match what is being said at that moment;
- no two graphics fight for attention;
- the animated portion keeps the source duration, resolution, FPS and audio stream;
  the horizontal end-screen adds 7.5 seconds under §0.3.

Add three measured checks, because "it looked fine in the plan" is not evidence:

- **Sample inside every transition window**, not only at steady state. A single frame per element cannot tell an animated reveal from one that collapsed; take two or three frames within each entrance and exit and confirm the mask actually moves.
- At each scene, inspect rendered frames at entry, full hold and exit. Compare
  the title, diagram and CTA pixel bounds with their planned anchors; catch
  temporary shifts, clipping and collisions, not only final positions. Correct
  unstable entrances and re-render before delivery.
- Check position through the full movement, including any bounce or scale
  overshoot. A graphic that lands in place but drifts outside its assigned area
  during entry or exit fails review. Keep a fixed anchor and adequate margin;
  shorten travel or use a fade when the available area is narrow.
- **Measure contrast in the output**: diff each element region against the same region of the untouched source, then compare the ink luminance with the local background. Aim for ≥ 4.5:1 on body text and ≥ 3:1 on large display text; on a coloured source background the brand palette can behave very differently from the design reference.
- **Measure glyph height in rendered pixels** (row extents of the ink), and compare it with any burned-in captions in the same frame — graphics that render smaller than the subtitles read as a mistake. Do not report the authored font size as the result.
- **Measure text-to-line clearance in every diagram and title**, including animated entrance and exit frames and pairs of simultaneously visible assets. A line, underline, arrow or frame must not run through a word or touch its outline. Keep at least 8 px of clear space in the rendered 1280×720 frame (scale with resolution); inspect the SVG text and path masks, compare neighboring layers, and verify the final pixels afterward.

Fix and re-render if anything is off. If you could not look at frames, say that only technical checks were done.

## 10. Grow the library

After a successful, reviewed render, promote only reusable, parameterisable elements to `templates/<category>/<new-id>/` (`template.svg`, `template.json`, `preview.png`), register them in `templates/catalog.json`, never overwrite an existing ID, never add project-specific or confidential material.

## 11. Deliver

Save the final MP4 in the job folder. Keep the plan, transcript and generated assets there for reproducibility. Do not create a separate `report.md` or other report file. In the chat that delivers the video, briefly state the input and output, the transcript used, the number of visual events, the checks performed and any material limitation.

For the approved models video, `stereo-animation-8bit-extended.mp4` is the selected result.
Use the example in `references/examples/models-8bit-720/` for its exact wording,
timings, two extra bounces, longer reading hold and reproducible render commands.
Preserve the existing source transcript; do not transcribe the finished render to check it.
Its approved treatment also has a dense chalk layer: six main animated scenes in the
first 115 seconds and a plan of 39 short semantic accents across the 250-second video,
with four accents entering in the opening eight seconds. Use these as the reference for
requests to make the animation "like the models video". Coverage alone does not prove
the animation is lively: inspect the number, variety and timing of actual entrances.

## 12. Final checklist (tick every item before saying "done")

- [ ] Input video exists and is the one the user meant
- [ ] Environment check passed (or I stopped and reported)
- [ ] Read visual-style.md and directing-rules.md
- [ ] Transcript found or generated, timing matches the cleaned video
- [ ] Contact sheet of the source viewed, speaker/subtitle zones identified
- [ ] Screencast value checked against speech; low-value screen covered with graphite and reclaimed for graphics, valuable screen kept readable
- [ ] Opening and every screen-share return checked; empty margins cropped around valuable content, with no aspect distortion or loss of relevant UI
- [ ] Full horizontal span of every useful application retained; speaker moved right when needed and remains wholly in frame
- [ ] Only StereoSam's camera tile remains visible in a conference recording; other participant tiles are covered
- [ ] Plaques requested for this new video (or previously specified), placed by its speech and checked in the final MP4
- [ ] Every plaque starts at or after 20 s and finishes at or before duration minus 40 s, including hops and exit
- [ ] Plan uses real video metadata, passes `--dry-run` (exit code checked)
- [ ] Subtitle/speaker zones measured on this file, not assumed
- [ ] Requested captions visually centered in the measured lower free band, including when a CTA is present
- [ ] In comparable screen-share layouts, a roughly 75%-width useful screen has been checked for complete UI visibility and zero overlay obstruction
- [ ] Graphic-led sections: coverage ≥ 90% and every gap ≤ 0.4 s; screencast gaps reviewed; every text element dwells ≥ 0.5 s at full opacity
- [ ] New graphic entrances counted and checked against the pace of speech; long static spans reviewed, opening contains a visible idea promptly
- [ ] New comparable videos reach at least twice the v8 semantic-entrance density, preferably three times, with word-color changes and persistent panels excluded
- [ ] Main scenes, short accents, safe areas and reviewed transitions checked using `references/quality-standard.md`; key results ready to summarize in chat
- [ ] Every template's contain scale ≥ 0.80 (otherwise replaced by `custom_svg`)
- [ ] Alpha bbox of every generated SVG verified inside its canvas
- [ ] Previous output deleted before re-rendering; output newer than plan and assets
- [ ] Rendered with `scripts/render.py` (no substitute pipeline) — or, if and only if the author asked
      for the air-reel layout (§0.1), with the job-local `build.py` from `references/examples/air-reel-720/`
- [ ] Animated portion keeps speaker, subtitles, size, timing and audio; low-value screen panel is limited to its measured region
- [ ] Horizontal output has the approved 0.5 s end-screen transition and 7 s full background hold; its dimensions/FPS match the source and its audio stream is unchanged
- [ ] No unsolicited subtitles; when explicitly requested, the separate subtitle step covers the spoken recording and the yellow text with black outline is checked against plaques and screencast
- [ ] Requested subtitles use official Latin spelling for English terms; the current spoken word alone turns purple at its aligned time
- [ ] No line, arrow, underline or frame touches text in diagrams or title transitions
- [ ] Rendered frames inspected after render, including inside each transition
- [ ] Contrast and glyph height measured on rendered pixels, not taken from the plan
- [ ] Only the selected final video remains among deliverable versions; no separate report file created

After the author explicitly approves a final video with no more edits, delete the
unsuccessful and superseded video variants (MP4, MOV and similar) from **that video's job folder**. Keep the
approved MP4, original inputs and any base video needed for reproducibility, plus
the plan, transcript and generated assets. Do not delete versions of other projects.

## 12.1 Links for video descriptions

Before writing a description for an approved horizontal video or vertical reel,
read its transcript and check the current product catalog at `https://stereosam.ru/`.
Propose the specific products, services or downloadable AI files that genuinely
fit this video's subject, with a brief reason for each recommendation. Give the
author a concrete proposed link list and ask which of those destinations to include
and whether to add or replace any. Do this even when an older description or the
examples below contain links; do not carry over irrelevant promotions. If the
author has already approved destinations for this video, use them without asking
again. Wait for the answer before creating links or sending the final description.

Every **horizontal-video** description must also link all four STEREO AI social
channels: Telegram, VC, VK and Dzen. Do not add social-channel links to Shorts.
These are a standing requirement for horizontal descriptions, not optional product suggestions.
The author-confirmed destinations are:

- Telegram «Про STEREO AI»: `https://t.me/pro_stereo_ai`
- VC: `https://vc.ru/id6211249`
- VK: `https://vk.ru/club244258930`
- Дзен: `https://dzen.ru/stereosam`

The author explicitly requires the VC and VK links to appear as the direct URLs
above, without UTM parameters or a short-link wrapper. The generator does not
accept these destinations. Apply this exception to horizontal video descriptions;
do not retry them through the generator or silently substitute another domain.
When the author selects an "Обучение вайбкодингу" link, its destination is the
main site `https://stereosam.ru/`, not a separate training page. Generate this
video's UTM short link to that main page.
When the author selects the AI files, send viewers to the library section at
`https://stereosam.ru/#library`, not to the old bot link. The UTM generator places
parameters after a destination fragment, which breaks that anchor. For this one
destination, generate the video's short link to `https://stereosam.ru/` and append
`#library` to the returned short URL. Check that the short link redirects to the
main page with UTM parameters and no fragment, and that the page contains an
element with `id="library"`; browsers then carry the short URL's fragment through
the redirect to the correct section. Do not use a generated link whose redirect
contains a broken fragment.

Check these destinations when possible. If a platform blocks automated checks,
use the address confirmed directly by the author without claiming an independent
check. If there is evidence that an address has changed, ask the author for its
current form; never guess an account from a similar name. Do not send a description
claiming to contain all four while one of their destinations is unknown. In
horizontal descriptions, place Telegram with the opening links and VC, VK and
Dzen in the closing link block. If the author also selected a link to
the main STEREO AI site for training, place that link at the start of the closing
block, where Telegram appeared in the earlier description layout.

For each approved product destination and any approved related-video link, and
for Telegram and Dzen in horizontal descriptions, create a fresh short
UTM link for this video via the existing Stereo Articles web generator. Follow
`/workspace/.agents/skills/stereo-articles/references/utm-generator.md` and use
its `scripts/utm_link.py` client. Determine the platform, destination and campaign
from the approved video and the author's answer; clarify any value that remains
ambiguous. Choose a unique, meaningful slug of at most five characters for each
link. Plan the whole video's links as one series: choose a short mnemonic prefix
for this video and number its links consecutively, for example `cl-1`, `cl-2`,
`cl-3`. Every generated link in that video's description, including Telegram and
Dzen, uses the same prefix and its own number; never repeat a slug within the group.
When revising a description, keep its existing working links and give a replacement
the next unused number in the same series. Do not reuse or retarget a previous
slug; an unused earlier link does not need to appear in the final description.
Use one campaign for the whole group, and choose a new prefix and campaign for each
new video so its links are distinct from those of every earlier video, even when
they lead to the same destinations. Keep
each complete slug within five characters; reserve enough room for two-digit
numbers when the group has ten or more links. If a proposed slug already exists,
select a different prefix and create a complete series under it; do not publish a
mixed group. Use only the short URL returned by the generator, with the scoped
`#library` suffix above when needed, then check that it opens
and leads to the intended destination when the destination permits automated
checks. A blocked check is not proof that an author-confirmed destination is wrong.
Never construct a short URL or UTM parameters by hand, reuse a previous video's
short link, or expose the generator's secret URL or token. If the generator cannot
be used safely, explain the limitation and do not invent a replacement link.

After **every** requested description edit, make the change yourself and send the
entire updated, ready-to-paste description in the chat. Include its opening, all
links, bullets, chapters when applicable, and hashtags. Never send only a replacement
line, diff or instructions for the author to splice into an earlier description.
Do not create a description file.

## 13. Description for horizontal videos after final approval

This section applies **only to horizontal videos** (width greater than height).
Check the approved video's dimensions with FFprobe before using this template.
For vertical videos, use §14 instead.

For a horizontal video, when the author explicitly says it is final and there are no more edits
(«правок больше нет», «это финальная версия, больше ничего менять не нужно», or equivalent), write a YouTube description
for **that approved video** in the same chat. This is a standing instruction; do not
wait for a separate request for a description. Do not write the description to a
`.txt`, `.md` or other file, and do not commit it to Git. Summarize technical render
checks separately in the video delivery message.

Use the existing full transcript of the source and the actual final timeline to
identify the main idea and chapter starts. Reuse a suitable transcript; do not
transcribe a finished clip to check it. Describe what the speaker actually says,
not what an old title, outline or rejected draft claimed. Make the opening a short,
natural hook around the **new video's** central question, followed by one or two
sentences explaining its useful takeaway. Start with a concrete situation or
problem a viewer will recognize, then say what this video helps them understand
or do; avoid opening with abstract definitions of the tools. The approved models
video's hook about
Claude and universal agent instructions is an example, not text to repeat for other
topics. Avoid claiming that instructions guarantee equal model performance.

After completing §12.1, follow this order, matching the format the author approved:

1. Short hook and explanation (about 2–3 sentences).
2. The approved product, service or AI-file links other than the main-site
   training link, with clear labels, followed by the Telegram link. Put a
   meaningful emoji before each link label, including the links near the start
   of the description; choose it for the destination rather than repeating one
   generic icon on every line.
3. `В видео:` and 3–5 concise bullets covering the main points.
4. `⏱️ ТАЙМКОДЫ` and a short list of major chapters, usually 4–7. Use real starts
   from the approved cut, `M:SS`, chronological order. Group nearby subtopics;
   do not fill the list with every minor beat. Phrase each chapter as a useful
   topic, not «результаты теста» when the takeaway is more specific.
5. An approved main-site training link, if any, followed by VC, VK and Dzen.
6. A short line of relevant hashtags.

Previously approved product labels may help with wording when those products fit
the video: Нейрозор; STEREO WordStat; Стартовый пакет вайбкодера StereoVibe;
Обучение вайбкодингу и ИИ-проекты. Check the current site and the author's answer
before using any of them. Use newly generated short URLs for approved product links.

Social labels: Telegram «Про STEREO AI»; VC; VK; Дзен. Generate separate UTM
links for Telegram and Dzen; use the direct VC and VK URLs from §12.1.

Copy the final description directly into the chat so the author can paste it.
The video file still follows the delivery rules in §11.

## 14. Description for vertical videos after final approval

This section applies **only to vertical videos** (height greater than width).
When the author explicitly approves the final reel with no more edits, write its
description directly in the same chat. Do not create a description file. Use the
existing transcript and the approved cut to identify the actual idea; adapt the
wording and hashtags to this reel. The Excel/ChatGPT copy below is a **format
example**, not text to repeat for unrelated videos.

Follow this compact format, without a `В видео` list or timecodes:

1. One or two short, natural sentences: a concrete hook and the main takeaway,
   with a lightly conversational tone like the example. Do not overclaim.
2. Approved product and related-video links, with clear labels and newly generated
   short URLs. Do not add a default `▶️ Полное видео:` line or social-channel links.
   Put a meaningful emoji before the label of **each** link (for example, a tool
   emoji for a product and a video emoji for a related video). Choose the emoji
   for that link's subject; keep the URL itself unchanged.
   If a full video is already available and the author chooses it, include its
   actual link; if it will be published later, say that it is coming soon instead
   of placing an empty link line. Keep a blank line between the opening, links and
   hashtags.
3. One short line of relevant hashtags. Use the example's tags only when they fit
   the current video.

Approved opening example; add the approved links after it, following the order
and URL rules above:

```text
ChatGPT уже умеет создавать Excel-таблицы и даже открывать их в собственном интерфейсе. Кажется, Microsoft Office придётся немного понервничать.
```

Write an opening and hashtags for the approved reel.
Copy the final description into chat.

## 15. Thumbnail and publication after the description

After delivering the approved video's description under §13 or §14, prepare its
thumbnail with the author, then proceed to publication after the author approves
the thumbnail and explicitly authorizes publishing. Do not upload a draft thumbnail
or publish a video while its title, description, thumbnail or visibility is still
being reviewed.

Before image generation, inspect recent thumbnails on the same channel and the
approved video's actual content. Decide the headline, one concrete visual idea,
layout, palette and exact text first; make one well-specified generation rather
than exploratory variants. Keep the channel's **minimalist realism** and visually
match its headline type. Alternate left/right headline placement across adjacent
videos. Choose the accent color with the neighboring covers in mind; avoid
repeating the immediately previous accent by habit. Technology belongs in the
frame only when it explains this video's subject. A quiet but meaningful visual
is better than a generic empty desk or unrelated decoration.

Spell products, models and tools in their official Latin form wherever that is
their original name (for example Hermes, Orca, Claude, Git). Every visible word,
including background screen text, must be real, correctly spelled and legible.
Do not use blurred, invented or pseudo-text. If genuine screen text cannot be
preserved, use a clean text-free visual explanation instead. Review the generated
image at full size and thumbnail size for spelling, subject relevance, font
similarity, safe margins and readability. If the exact font cannot be verified
from source artwork, say so rather than claiming an exact match.
After the author explicitly approves the final thumbnail, delete rejected
thumbnail drafts from the job folder. Keep the approved image and any source
materials needed to recreate it. Do not infer approval from silence.

## 16. YouTube publication workflow

For videos made under `/workspace`, also follow the section «ТЗ, готовые материалы и публикации в WEEEK» of `/workspace/AGENTS.md`. Once the author has approved the final video, thumbnail, title and full description, prepare one publication file with that exact copy, every link, the approved card and end-screen targets with times where applicable, and the product promoted in the video. For a vertical Short without cards or an end screen, record that these are not used; never invent targets. Attach the publication file together with the approved MP4 and thumbnail to the publication task in the existing «YouTube канал» project on its planned release date. The description still goes to the author in chat first under §13 or §14. Do not claim WEEEK reminders are active without checking them. When the author asks for changes from WEEEK comments, read the comments, revise the source materials, show the new version for approval, and then attach it to the same task and comment on the changes.

When uploading a Short in YouTube Studio, always choose a relevant already
published video in the **«Похожие видео»** field. Propose the closest topical
match in the publication package and verify the chosen video in Studio before
publishing. If there is no suitable published video, ask the author for a target;
do not select an unrelated video just to fill the field. The approved Claude
site reel uses «3 причины бана в Claude» as its related video. A link in the
description does not replace this Studio field.

For each approved video, propose several catchy, truthful YouTube title options
grounded in its actual content. Ask the author to choose one. Use the approved
description and thumbnail, and choose tags that fit this particular video.
Keep names originally written in Latin letters in Latin letters, including
Hermes, Orca and Git.

The routine video-specific fields are the video file, thumbnail, title,
description and tags. Change other upload settings only when the author asks
for that video. Ask for any missing choices needed to publish; retain the
author's choices already given in the conversation. For the initial publishing
workflow, prepare a draft for review. Once the author has approved the result
and explicitly authorizes open publication, publish it for everyone. On later
videos, publish directly only if the author has authorized that workflow.

For every horizontal upload, copy the end-screen elements from the latest
published horizontal video on this channel. Place them across the final seven
seconds of the appended background from §0.3. Check the timing in YouTube
Studio and visually verify that the subscribe circle and recommended-video
boxes do not obscure the social names and links along the bottom.

Add video cards for each upload. Before choosing their targets, ask the author
which on-channel videos to recommend and offer relevant candidates based on
this video's subject. Recommend only videos on the same channel; a recent
Short is suitable when its topic fits and Studio allows it. Space the cards
through the video, with one near an early relevant section and another near a
late relevant section, rather than clustering them. Verify both targets and
timestamps in Studio before saving. For the Hermes/Orca video, the approved
pair was the memory-related Short at 0:47 and the latest horizontal video
about instruction files at 3:20.

Before publishing, check the selected video, title, full description,
thumbnail, tags, audience and any other settings the author explicitly chose,
card targets and times, end-screen placement, copyright-check result and
visibility. If an upload attempt creates a duplicate draft, verify its ID,
filename and duration, then remove only the unused duplicate. After publishing,
confirm that Studio shows `Для всех` and record the public video URL.
