# Farina Pizzeria, website concept

Design concept, not the official website. Plain HTML, CSS and JavaScript: no build step, no tracking, no libraries.

**Open it:** double click `index.html`.

| Change | Where |
| --- | --- |
| Dishes, descriptions, prices | `MENU` in `tools/page.py`, then `python3 tools/page.py > index.html` |
| Hours | `openState` in `main.js`, plus the table and `LD` in `tools/page.py` |
| Food artwork | `tools/bake.py` (drawn from maths), then `sh tools/bake-all.sh` |

**Add a real photo:** each dish shows its photo slot number. Put the file in `assets/`, point that dish's `<img src>` at it and add `class="photo"`. It fills the slot. Then delete the `Photo slot` label.

**Before going live:** remove the `noindex` line, confirm every dashed placeholder, and point the `og:image` link at the real domain.

Fonts: Anybody and Familjen Grotesk, both under the SIL Open Font License.
