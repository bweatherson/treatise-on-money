# Working notes: Quarto edition of Keynes, *A Treatise on Money* (1930)

## Sources (in `source/`)

| Volume | HathiTrust id | Copy | Files |
|---|---|---|---|
| I  | `uc1.32106012042997` | UC, 1930 Harcourt, Brace issue, 392 scans | `zips/v1-*.zip` → `v1/` (page text), `pdf/v1-*.pdf` (39 MB) |
| II | `uc1.32106012043003` | UC, 1930 Harcourt, Brace issue, 730 scans | `zips/v2-*.zip` → `v2/`, `pdf/v2-*.pdf` (74 MB) |

- `v1/NNNNNNNN.txt` is one OCR text file per page scan ("seq"). For Volume I,
  printed page p is seq p + 24, and PDF page = seq + 1 (the PDF starts with a
  HathiTrust colophon).
- `bbox/v1.html` holds the PDF's word boxes (`pdftotext -bbox`). They're used
  for layout only (indentation, type size), not for text.
- `pages/v1/pNNN.png` holds page scans extracted on demand by
  `scripts/pageimg.sh 1 135 136`.
- HathiTrust's colophon notes that Google asks that its images and OCR not be
  re-hosted or used commercially. The underlying 1930 text is public domain in
  the US, and the corrected text here is our own work. Still, don't publish the
  raw scans or zips alongside the book.

## Pipeline

```
python3 -I scripts/build.py 1      # regenerate text/vol1/chNN.qmd and the chapter list in _quarto.yml
quarto render                      # or: quarto preview
```

- `scripts/structure_v1.py` has the chapters and sections, transcribed from the
  printed Contents. `build.py` uses it to find chapter starts and to match
  section headings.
- `scripts/layout.py` rebuilds lines from the PDF word boxes. `build.py` aligns
  each OCR text line with a PDF line to get:
  - **paragraph starts** from indentation (the text files have no paragraph breaks);
  - **footnotes** from type size (under 9.4 units in the PDF), plus footnotes
    that continue across pages;
  - **block quotations** (small type that isn't at the foot of the page);
  - **display material** (equations, tables, diagrams): short lines set off the
    margin. These come out as yellow "Unreconstructed OCR" blocks.
- Hyphenation at line ends is resolved against a lexicon built from the book
  itself plus `/usr/share/dict/words`. Em-dashes, which the OCR reads as hyphens,
  are restored by rule (for example `State-is` becomes `State—is`).
- `build-report-v1.md` lists everything the script couldn't decide.

### Hand edits are protected

Every chapter file starts with front matter `status: ocr`. **Before editing a
chapter by hand, change it to `status: in-progress`** (or `proofread` when
done). `build.py` only overwrites files whose status is still `ocr`.

## Status (27 Nov 2026)

- **Volume I is proofread.** All 21 chapters and the Preface have been checked
  page by page against the scans, and every chapter is marked
  `status: proofread`.
  - All equations (displayed and inline), tables, diagrams (Ch. 1, as
    Mermaid) and graphs (Ch. 20, as SVG) are rebuilt.
  - Italics, em-dashes, quotation marks, paragraph breaks and footnote
    positions are restored.
  - Missed footnotes are added and misnumbered ones fixed.
  - `scripts/check.py 1` reports no problems: every page from 1 to 363 has
    exactly one marker, and every footnote reference has a definition.
  - The rendered HTML has no MathJax errors.
  - Spot-checked against the scans by hand: pp. 60 (table), 188 (six
    footnotes), 239 (equations) and 323 (figures).
- The first-pass OCR output is kept in `source/firstpass/text/` for
  comparison, e.g. `diff source/firstpass/text/vol1/ch10.qmd text/vol1/ch10.qmd`.
- **Volume II is proofread** (Chs. 22–38 and Keynes's Index), with every
  page checked against the scans and every file marked `status: proofread`.
  - **Rebuilt material:** 64 tables (including the sideways gold table on
    p. 295) and the equations throughout, with no MathJax errors.
  - **Chart:** the p. 354 chart is redrawn as SVG, with an editorial note that
    its curves are hand-traced and approximate.
  - **Restored:** italics, dashes, quotation marks and footnote positions.
  - **Checker:** `scripts/check.py 2` reports no problems, and pp. 3–408 each
    have one marker.
  - **Spot-checked by hand:** pp. 295 (gold table), 354 (chart), 397 (table)
    and 407–408. I also checked Index p. 414, left column.
  - **The last page, p. 408,** was at first missing from the build, because the
    structure file ended Ch. 38 at p. 407. It has now been added and proofread.
  - **Chapter 30** was split into halves for parallel work and merged back
    (`scripts/merge_split.py`). The halves are kept in
    `source/firstpass/split-halves/`.
  - **Index:** 1,245 entries, back in printed order and checked against the
    scans, with 1,631 page links. Every link resolves.
    - Corrected page numbers need re-linking: run
      `python3 -I scripts/relink_index.py`.
    - The printed Index sometimes has a third level of indentation; it is
      flattened to two levels here.
- The first-pass OCR output of both volumes is kept in `source/firstpass/text/`.

### Open questions for the editor (CHECK comments still in the text)

- **p. i.19 (Ch. 1):** the mark after "partly due" is damaged. It is read as a
  comma, but it could be a full stop.
- **p. i.268 (Ch. 17):** the subscript in "$M_3$ to provide for (4)" is clogged
  with ink. Context suggests 3, but the glyph could be 2.
- **p. i.359 (Ch. 21):** the 1930 printing runs "willhave" together, and it is
  kept as printed. Restore the space?
- **p. ii.383 (Ch. 37):** "kick-back" is broken at a line end and appears
  nowhere else, so the hyphen is a guess.
- **p. ii.402 (Ch. 38):** the same applies to "inter-allied", which keeps its
  hyphen by analogy with "Inter-governmental".

### Judgement calls made without a CHECK

- **Misprints kept as printed:**
  - "entrepeneurs" (i.124), "from a a reduction" (i.201), "Federal Reserve
    Roard" (ii.15 n.), "given on page above" (ii.39).
  - Two Index references with no volume marker (Beveridge "72 n.", Gini
    "181 n."). These are left unlinked.
- **Arithmetic slips in Keynes's tables kept as printed:**
  - ii.297: the 1929 column adds to 2068 but is printed as 2078.
  - ii.18: one figure is printed as 51 where the calculation gives 51.6.
- **Footnote marks (ii.271):** the table swaps two marks, so Spain's mark
  points to the note about Holland and vice versa. They are kept as printed.
  Consider an editorial note.
- **Hyphens at line ends:** "middle-men" (i.193), "Under-consumption" (i.178)
  and "extra-ordinary" (ii.369) are each hyphenated at a line break, so the
  hyphen is a judgement call.

### Build-script fixes made for Volume II (learned from Volume I)

- Page markers: placed before the first word of a page, or after a word that
  is hyphenated across the break. They were one word late before.
- Page markers are no longer lost when a page opens with a section heading.
- Literal `$` is escaped, and paragraph-initial "(1)", "(a)", "I." and "A."
  are escaped so they don't become lists.
- Signature marks such as "VOL. I 2 A" and "2 A" are stripped.
- Still to do:
  - Footnotes that run onto the next page, and footnotes with mathematics or
    numbered lists in them, often become `>` quotes in the body.
  - Block quotes come out one `>` paragraph per printed line.
  - Running heads misread as "Bk. П" leak into the text.
  - Subscripts are misread (P₂ as "P.", "Pa"; I₁ as "I,") and Π as "II".
  - Chapter titles still come from the Contents, not the printed heading.
  These are all fixable by hand, as in Vol. I, but worth improving before
  building Vol. II.

## Conventions decided so far

- Page markers: `[23]{#v1p23 .pagenum}`, placed after the word that runs over
  the page break. Anchor ids `v1pNN` can be used to link from the index.
- Footnote labels: `[^v1p6n1]`, i.e. volume 1, page 6, note 1. They're
  unique across the book.
- Sections are unnumbered headings with Keynes's labels in the text; chapters
  use Quarto's numbering, which matches Keynes's continuous 1–38.
- Chapter openings: the first word, in capitals in the original, is set as
  `[Word]{.smallcaps}`.
- Straight quotes in the source; Pandoc curls them on output.
- Chapter and section headings use the wording printed in the text where it
  differs from the Contents. The full list of conventions is in
  PROOFREADING.md, including the decisions made during Vol. I.
