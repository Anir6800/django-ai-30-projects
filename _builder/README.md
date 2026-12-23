# Author tools (students can ignore this folder)

Needs Python with `django djangorestframework pypdf reportlab python-dotenv requests whitenoise`, and Node with `pptxgenjs` and `playwright`.
`deck.js` also needs `APPLY_THEME` set to the path of the pptx skill's `apply_theme.js`.

1. `python build.py p01` creates the 20 part folders from `p01/partNN.py`.
2. `./check_part.sh p01 7` runs one part in a real browser and saves its screenshot.
3. `node deck.js <decks.json> p01/final.json` creates the slides.
4. `python index.py` updates the README files.
