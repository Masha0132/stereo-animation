# Template library

The nine SVG templates are parameterized by each template's `template.json`. The renderer reads `templates/catalog.json`, checks field names and limits, substitutes values safely, rasterizes SVG overlays, and places them over the source video.

Template categories: `section-title`, `key-phrase`, `process-flow`, `concept-diagram`, `comparison`, `info-card`, `statistics`, `warning-highlight`, and `lower-third`.

For each template element, the agent may provide an optional `placement` object in `animation-plan.json` with normalized `x`, `y`, `width`, and `height` values (0–1). This scales the visible template artwork proportionally into the requested area and is useful when the default composition would overlap the speaker or important screen content. If omitted, the template uses its native composition.

The shared components and motion presets are in `_shared/`.
