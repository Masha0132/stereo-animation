# Fonts for STEREO AI

## Manrope — REQUIRED

Manrope is the required font for **all added graphics** and for any existing subtitles whose styling is controlled by this workflow. Use the font weights needed by the design (400–800). Manrope supports Cyrillic.

Source: https://fonts.google.com/specimen/Manrope

Install the font on the render machine before rendering, otherwise the renderer may silently fall back to a different font:

- Linux: install the Manrope variable font (`.ttf`/`.woff2`) in `~/.fonts/` or the system font directory, run `fc-cache -f`, then check `fc-list | grep -i manrope`.
- Windows: install the font for all users, then verify that Manrope appears in the installed fonts list.
- Verify Cyrillic glyphs render correctly in a test SVG before the first job.

The font binary is not bundled in this archive. If you redistribute the font file, keep its SIL Open Font License 1.1 notice.
