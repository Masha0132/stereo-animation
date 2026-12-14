# Template library

The nine SVG templates are parameterized by each template's `template.json`. The renderer reads `templates/catalog.json`, checks field names and limits, substitutes values safely, rasterizes SVG overlays, and places them over the source video.

Template categories: `section-title`, `key-phrase`, `process-flow`, `concept-diagram`, `comparison`, `info-card`, `statistics`, `warning-highlight`, and `lower-third`.

For each template element, the agent may provide an optional `placement` object in `animation-plan.json` with normalized `x`, `y`, `width`, and `height` values (0–1). This scales the visible template artwork proportionally into the requested area and is useful when the default composition would overlap the speaker or important screen content. If omitted, the template uses its native composition.

The shared components and motion presets are in `_shared/`.

Every template and component is drawn in the chalk palette of `references/visual-style.md` §2: chalk white `#EAEAE5` for text, icons, arrows and frames, chalk gold `#EEB255` for accents, underlines and warnings, chalk coral `#E8665A` for negation only, over the footage's own graphite tone. Frames are rough hand-drawn outlines rather than geometric rectangles; there are no gradients, no glow and no filled flat shapes except the statistics meter fill. New templates must follow the same palette and line character — do not reintroduce the retired purple scheme (`#C15BEA`, `#ED56E4`, `#0B0716`, `#1C1730`, `#DC7858`, `#D6A94F`).
