# Fonts for STEREO AI

## Manrope — REQUIRED

Manrope is the required font for **all added graphics** and for any existing subtitles whose styling is controlled by this workflow. Use the font weights needed by the design (400–800). Manrope supports Cyrillic.

Source: https://fonts.google.com/specimen/Manrope

Install the font on the render machine before rendering, otherwise the renderer may silently fall back to a different font:

- Linux: install the Manrope variable font (`.ttf`/`.woff2`) in `~/.fonts/` or the system font directory, run `fc-cache -f`, then check `fc-list | grep -i manrope`.
- Windows: install the font for all users, then verify that Manrope appears in the installed fonts list.
- Verify Cyrillic glyphs render correctly in a test SVG before the first job.

The font binary is not bundled in this archive. If you redistribute the font file, keep its SIL Open Font License 1.1 notice.

## CairoSVG only knows normal and bold

`scripts/render.py` rasterizes the SVG with CairoSVG, which uses cairo's toy font API: a numeric `font-weight` collapses to normal or bold, so `800` renders as 700 and `600` renders as 700 as well. The installed static Manrope faces register as separate families, so the heading weight must be requested through the family name:

| Intended weight | Write in the SVG |
|---|---|
| 500 Medium | `font-family="Manrope Medium, Arial, sans-serif"` |
| 600 SemiBold | `font-family="Manrope SemiBold, Arial, sans-serif"` |
| 700 Bold | `font-family="Manrope, Arial, sans-serif" font-weight="700"` |
| 800 ExtraBold | `font-family="Manrope ExtraBold, Arial, sans-serif"` |

Measured ink coverage of one 64 px line: Medium 8337 px, SemiBold 9511 px, Bold 10696 px, ExtraBold 11924 px. With the plain family and `font-weight="800"` the result was the Bold value — headings came out one weight lighter than `visual-style.md` asks for. All library templates now name the family explicitly.

Two traps when checking this: there is no `Manrope Bold` family (`font-family="Manrope Bold"` silently falls back to DejaVu Sans), and `fc-match "Manrope:weight=500"` returns ExtraBold for every weight, so verify by rendering a test line and measuring it, not by querying fontconfig.
