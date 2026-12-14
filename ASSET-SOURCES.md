# Free asset sources for STEREO AI

This file records the recommended sources and their use in this project. Check the source license again before adding new files to the pack.

## Typography

**Manrope** — https://fonts.google.com/specimen/Manrope

- Use as the primary typeface.
- Cyrillic is supported.
- Google Fonts metadata lists variable weights 200–800.
- License: SIL Open Font License 1.1.
- Font binaries are intentionally not bundled in this archive. Install Manrope on the machine that renders the videos and keep the OFL notice if you redistribute the font file.

## Generic outline icons

**Tabler Icons** (a curated subset of 115 outline SVG files is included under `assets/icons/tabler/`) — https://tabler.io/icons / https://github.com/tabler/tabler-icons

- Large collection of consistent SVG outline icons.
- Included subset: 115 icons grouped by AI, development, data, process, alerts, media, interface and communication.
- License: MIT. The original notice is included at `assets/icons/tabler/LICENSE.txt`.
- Keep the MIT copyright and license notice when redistributing copied icon files.
- Use for small supporting symbols; keep diagrams and hand-drawn arrows in the STEREO style.

**Lucide** — https://lucide.dev/icons/ / https://github.com/lucide-icons/lucide

- Alternative clean outline SVG icon collection.
- License: ISC.
- Keep the ISC license notice when redistributing copied icon files.

## Hand-drawn diagrams and graphics

**Rough.js** — https://github.com/rough-stuff/rough

- Generates sketch-like lines, shapes and SVG paths.
- License: MIT.
- Optional enhancement for the future renderer; not required for the initial SVG templates.
- If integrated into a build, pin a tested version rather than loading `latest` at runtime.

The current pack already includes original hand-drawn-style SVG components. Rough.js is not a required dependency for renderer v1; it can be considered later if more advanced procedural sketch drawing is needed.

## Brand logos and screenshots

For third-party product logos, prefer official media/brand-resource pages. Simple Icons (https://simpleicons.org / https://github.com/simple-icons/simple-icons) can help locate SVG brand marks, but its project-level CC0 license does not automatically mean every icon has the same license. Check the individual icon entry and brand guidelines before use. A logo is a trademark, not just a decorative icon.

For real product interfaces, use screenshots supplied by the user or publicly available official product material. Do not invent a screenshot or present a generated interface as an authentic product UI.

## Motion

The pack includes reusable motion presets in `templates/_shared/motion-presets/`. Renderer v1 implements the entrances fade-in, slide-up, slide-left, slide-right, drop-in, scale-in, zoom-in, pop-in, draw-on, wipe-up, wipe-down, wipe-center and staggered delays between separate elements, and the exits fade-out, slide-out-down, slide-out-up, slide-out-left, zoom-out and wipe-out-left. FFmpeg is the compositor, not an asset library.
