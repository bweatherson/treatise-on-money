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

## Page-by-page review dashboard

Open <http://localhost:4322/>. It shows each printed page's scan beside the
text made from it. It only listens on localhost.

- **Running it:** a macOS LaunchAgent,
  `~/Library/LaunchAgents/local.treatise-on-money.review.plist`, starts the
  server at login and restarts it if it stops. Its output goes to
  `~/Library/Logs/treatise-review.log`. The "review" entry in
  `.claude/launch.json` opens the running server but doesn't start one.
  - **Editing chapter files** needs no restart: the server rereads a file
    when it changes.
  - **Restart it** after changing `scripts/review_server.py`:
    `launchctl kickstart -k gui/$(id -u)/local.treatise-on-money.review`.
  - **Stop it** until the next login:
    `launchctl bootout gui/$(id -u)/local.treatise-on-money.review`. To
    remove it for good, do that and then delete the plist file.
  - **Without the agent,** run `python3 -I scripts/review_server.py` from the
    project folder and leave the terminal open.
- **Pages:** 777 of them: Preface v–viii, Vol. I 1–363, Vol. II 3–408 and the
  Index 409–424, leaving out the Book title pages.
  - **How pages are cut:** each chapter file is cut at its page markers. A
    page's footnotes are the definitions referenced on it.
  - **Split tables:** where a page break falls inside a table, the whole
    table goes with the page that holds most of it. The other page shows it
    greyed out. This happens at i.46–47, i.236–237, ii.33–34 and ii.160–161.
- **On each page,** choose one of two actions:
  - **Correct, next page** (C).
  - **Suggest a change** (S): a comment, an edit of the page's Markdown, or
    both, with a preview.
- **Other keys:**
  - ← and → turn pages.
  - N goes to the next unchecked page.
  - O shows all pages, coloured by status.
  - G goes to a page (19, i.19, ii.402 or v).
  - Click the scan to zoom in on that spot.
- **Saved to `review/state.json`:**
  - Each mark, with a fingerprint of the page's text. If the text changes
    later, the page shows as "changed since checked".
  - Each suggestion: the comment, plus the page's original and proposed text
    when it was edited.
- **The server never edits the chapter files.** Applying suggestions is a
  separate step: each is checked against the current text before it goes in.
- **Scans** are extracted from the PDFs when first viewed and cached in
  `source/pages/review/`, which git ignores.

## Status (28 Nov 2026)

- **All proofreading so far is automatic.** Claude agents compared every page
  with its scan and corrected the text. Scripts then checked page markers,
  footnotes and MathJax, and Claude spot-checked a few pages against the scan
  images. The editor has settled the CHECK questions but has not yet read the
  text.
  - **What `status: proofread` means:** this automatic pass, plus protection
    from `build.py`. It does not mean a person has proofread the chapter.
  - **Manual proofreading** is in progress, page by page, with the review
    dashboard below. Its progress is recorded in `review/state.json`.
- **Volume I is automatically proofread.** All 21 chapters and the Preface
  have been checked page by page against the scans, and every chapter is
  marked `status: proofread`.
  - All equations (displayed and inline), tables, diagrams (Ch. 1, as
    Mermaid) and graphs (Ch. 20, as SVG) are rebuilt.
  - Italics, em-dashes, quotation marks, paragraph breaks and footnote
    positions are restored.
  - Missed footnotes are added and misnumbered ones fixed.
  - `scripts/check.py 1` reports no problems: every page from 1 to 363 has
    exactly one marker, and every footnote reference has a definition.
  - The rendered HTML has no MathJax errors.
  - Spot-checked against the scan images (by Claude): pp. 60 (table), 188
    (six footnotes), 239 (equations) and 323 (figures).
- The first-pass OCR output is kept in `source/firstpass/text/` for
  comparison, e.g. `diff source/firstpass/text/vol1/ch10.qmd text/vol1/ch10.qmd`.
- **Volume II is automatically proofread** (Chs. 22–38 and Keynes's Index),
  with every page checked against the scans and every file marked
  `status: proofread`.
  - **Rebuilt material:** 64 tables (including the sideways gold table on
    p. 295) and the equations throughout, with no MathJax errors.
  - **Chart:** the p. 354 chart is redrawn as SVG, with an editorial note that
    its curves are hand-traced and approximate.
  - **Restored:** italics, dashes, quotation marks and footnote positions.
  - **Checker:** `scripts/check.py 2` reports no problems, and pp. 3–408 each
    have one marker.
  - **Spot-checked against the scan images (by Claude):** pp. 295 (gold
    table), 354 (chart), 397 (table), 407–408, and the left column of Index
    p. 414.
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

None at present.

### CHECK questions resolved by the editor

- **p. i.19 (Ch. 1):** the scan shows a full stop after "partly due" (a round
  dot with no tail), but the sentence needs a comma: "partly due, I think, to a
  confusion". The comma is printed. A fault like this may come from the
  printing rather than the setting, and other printings may not have it.
  Close-up: `source/pages/v1/zoom/CHECK-i019.png`.
- **p. i.268 (Ch. 17):** the subscript in "$M_3$ to provide for (4)" is smudged
  with ink. It is read as 3: its rounded base fits a 3, not the flat base of the
  2s on the page, and item (4), the "bear" position, belongs to the
  savings-deposits, $M_3$. Close-up: `source/pages/v1/zoom/CHECK-i268.png`.
- **p. i.359 (Ch. 21):** the scan runs "willhave" together; the space is
  restored. The scan looks distorted rather than mis-set: the final "l" of
  "will" sits a little low, and "have" doesn't reach the right margin. No
  typesetter would do either deliberately. The likeliest cause is a small
  crease in the page affecting the scan, or else a printing fault.
- **Hyphens at line ends** (pp. ii.383, ii.402, and three cases that had no
  CHECK). Each word is split at a line end, so the scan can't show whether the
  hyphen is real. Each was settled from the mid-line forms in the Treatise
  first, then from Keynes's other books:
  - "Under-consumption" (i.178): hyphen kept. The Treatise's own Index prints
    "Under-consumption" mid-line, and the *General Theory* hyphenates it
    7 times.
  - "inter-allied" (ii.402): hyphen kept. The *Economic Consequences of the
    Peace* hyphenates it all 3 times ("Inter-Allied" 2×, "inter-allied" 1×).
  - "middlemen" (i.193): closed up from "middle-men". Volume II prints
    "middleman" and "middlemen" closed up, mid-line.
  - "extraordinary" (ii.369): closed up from "extra-ordinary". It is closed
    up about 15 times in the Treatise, 15 in the *Peace* and 4 in the
    *General Theory*.
  - "kick-back" (ii.383): no occurrence in any of the three books. The hyphen
    is kept as the safer choice.
  - Sources checked: the *Peace* from Project Gutenberg (1920 Harcourt, Brace
    and Howe edition), and the *General Theory* from Project Gutenberg
    Australia (apparently the 1973 *Collected Writings* text). Neither is a
    Macmillan London printing, so they support the Treatise's own evidence
    rather than override it.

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
