---
name: kdp-coloring-book-pipeline
description: Build Amazon KDP paperback coloring books end to end - generate 50 pages with Codex CLI, validate every page, build the 8.5x11 interior and wraparound cover PDFs, write the listing, and hand a "save as draft" upload prompt to Claude Desktop. Use when the user asks to make, build, validate, list or upload a KDP coloring book, or to plan the next books in a series.
license: MIT
metadata:
  author: PlusPioneers
  version: "1.0.0"
---

# KDP coloring book pipeline

One book = one folder: `books/<book>/` with `scenes.txt`, `raw/` (pages), `cover/front_art.png`, `rejects/` and `out/`.

## Rules (never skip)

- **Research with proof.** Every market claim (BSR, competitor count, price) links to a saved source file or URL.
- **Validate every page at full size** before building: correct limb/head/hand counts, closed outlines, no gray or text, and the page matches the theme. Move failures to `rejects/`, tighten that line in `scenes.txt`, regenerate.
- **The human publishes.** Agents stop at "Save as Draft". Every upload prompt must say `DO NOT click Publish`.
- **KDP limit:** new accounts get about 2 new paperbacks per week (resets Sunday 00:00 UTC). Saving drafts does not count.
- Keep large files (models, downloads) on the data drive, not the system drive.

## Workflow

1. **Market check.** Search the keyword on Amazon, record median BSR, newcomer count, price and ratings. Seasonal themes look dead off-season; judge them only in season and go live ~5-6 weeks before the holiday.
2. **Scenes.** Write 50 lines in `scenes.txt`: `xx01.png: <one simple scene>`. State counts explicitly for animals that often go wrong ("exactly four legs", "no hands").
3. **Generate.** From `books/`: `bash scripts/gen2.sh <book> "<subject style>"`. It skips files that already exist, so rerun to fill gaps. Run one book at a time (429 rate limits). Codex sometimes saves descriptive filenames - rename them to the expected `xxNN.png`.
4. **Validate** (see Rules). Also validate `cover/front_art.png`.
5. **Build** (from `books/`):
   ```bash
   python scripts/build_interior.py <book> "<Title>" "<Subtitle>" "<Brand>"      # -> out/interior.pdf (50 pages -> 108 PDF pages)
   python scripts/build_cover.py <book> 108 "<Title>" "<Subtitle>" "<Brand>" "<back blurb>"   # -> out/cover.pdf + cover_preview.jpg
   ```
   Run from `books/` - a wrong working directory gives a tiny PDF. Check the page count, then look at `cover_preview.jpg`. The barcode box is left blank on purpose: KDP prints its own, so leave "barcode included" unchecked.
   Edit `scripts/author_note.txt` for the last-page note (needs Windows `Gabriola.ttf` or change `FONT_NOTE`).
6. **Listing.** Copy [references/listing-template.md](references/listing-template.md) to `out/listing.md` and fill it in.
7. **Upload prompt.** Copy [references/upload-prompt-template.md](references/upload-prompt-template.md) to `out/claude_desktop_prompt.md`, paste it into Claude Desktop (signed in to KDP). A KDP HTTP 500 on cover upload usually works on retry.
8. **Publish** - the human clicks Publish, after checking the previewer shows the right page count and one barcode.

## Dependencies

Python 3 with Pillow; Codex CLI (`codex exec`) with image generation; Arial and Gabriola fonts (Windows paths in the scripts - change for macOS/Linux).
