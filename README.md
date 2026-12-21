# 和色(Wa-Iro)

630 traditional Japanese colors (和色), with ways to browse and use them:
an interactive color wheel (`index.html`), a swatch list (`list.html`), a palette
maker for 3, 4 and 5 color combinations (`palette.html`), and every color as a
CSS variable (`color.css`). Colors that share a HEX code are kept once.

## Files

- `index.html` — interactive color wheel. Tiles are arranged by hue around the
  circle and by lightness from the center (pale) to the rim (dark). Click a tile
  to see its name, reading, romaji, HEX, RGB and HSL; use the search box to
  filter.
- `list.html` — the same 630 colors as a swatch grid.
- `palette.html` — palette maker. Choose a base color (or pick one from the
  630 colors), a palette size (3, 4 or 5) and a harmony type (Auto, Analogous,
  Contrast, Split, Triad, Tones) to build a palette. Click a swatch to copy its
  HEX, or copy all HEX codes at once.
- `color.css` — all 630 colors as CSS custom properties (`--aka: #e6002f;`).
  Names are the romaji readings; colors that share a reading get a numeric
  suffix (`--aka`, `--aka-2`). Use them like `background: var(--sakura)`.
- `wairo-colors.csv` — color data (`kana,romaji,name,hex`).
- `wairo-colors.md` — color data as a Markdown table.
- `build_wheel.py` — builds `index.html` from `wairo-colors.csv`.
- `build_palette.py` — builds `palette.html` from `wairo-colors.csv`.
- `build_css.py` — builds `color.css` from `wairo-colors.csv`.

## Notes

- wa-iro.com: 313 colors, with kana readings, romaji and HEX.
- iro-code.com 和色図鑑: 317 additional colors whose HEX is not already listed
  (romaji comes from the page slug).
- 630 colors in total.

## Rebuild

```sh
python3 build_wheel.py
python3 build_palette.py
python3 build_css.py
```
