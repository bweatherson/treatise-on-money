# Proofreading conventions for the Quarto *Treatise on Money*

The chapter files in `text/vol1/` were generated from Google's OCR. The goal of
proofreading is a text that matches the 1930 printing word for word, with
equations, tables and diagrams rebuilt, in the Markdown conventions below.
The page scans are the authority, not the OCR.

## Tools

- Full-page scans: `source/pages/v1/pNNN.png` (printed page NNN, zero-padded:
  `p007.png`). Read them with the Read tool.
- High-resolution crops for footnotes, tables and equations:
  `python3 -I scripts/pagezoom.py 1 PAGE TOP BOTTOM`, e.g. `... 1 6 0.7 1.0`
  for the foot of p. 6. It prints the path of the PNG it wrote. Use it
  whenever small type, subscripts, primes or figures are not perfectly clear.
- To check how a word is spelt or hyphenated elsewhere in the book:
  `grep -o -h "word-ish" text/vol1/*.qmd | sort | uniq -c`.

Do **not** run `scripts/build.py` or `quarto render`. Edit only the chapter
files you have been assigned.

## Workflow for each chapter

1. First change the front matter to `status: in-progress`, before any other
   edit. (The build script overwrites files still marked `ocr`.)
2. Go page by page. The text of printed page N runs from the marker
   `[N]{#v1pN .pagenum}` to the marker for N+1. Read the scan of page N, then
   compare it line by line with the text and fix everything that differs.
   For a chapter's first page, the marker sits just under the `#` heading.
3. Check the entries for your pages in `build-report-v1.md`.
4. When the whole chapter is done, set `status: proofread`.

## What to fix

**Words and punctuation.** Correct OCR errors so the text matches the scan
exactly. Keep Keynes's spelling ("realised", "connexion", "to-day"), his
capitalisation ("Bank-rate", "Money-of-Account" as printed at that spot),
and his punctuation, including full stops in "Vol. I.", "Chapter 10" and so
on. Don't modernise, correct or "improve" anything. Drop the space that
1930 typesetting puts before `:` `;` `?` `!`.

**Paragraphs.** One paragraph per block, with a blank line between blocks.
Check every paragraph break against the indentation in the scan. A paragraph
that runs over a page break is a single block.

**Dashes and hyphens.**
- Em-dash `—`, with no spaces: "Chartalism—the doctrine".
- En-dash `–` for ranges: "1914–18", "pp. 294–296".
- Hyphen `-` for compounds, as printed. When the scan breaks a word at the end
  of a line, decide from other occurrences in the book whether the hyphen
  belongs to the word.

**Quotation marks.** Use straight `"` and `'` in the source; Pandoc curls
them. Put the punctuation where the scan has it ("Money". is common).
Restore any quotes the OCR lost.

**Italics.** Restore italics with `*...*` exactly where the scan has them:
book and journal titles, foreign words and phrases, *i.e.*, *e.g.*, *vide*,
*op. cit.* (only where italic in the scan), Keynes's emphasis, and italic
letters such as the coefficient *e*. Italic letters used as mathematical
symbols go into math, as below.

**Small capitals.** The opening word or words of a chapter are in capitals
in the original. Write them as `[Money-of-Account]{.smallcaps}` (the first
letter capital, the rest as in running text). Other small-cap text, such as
the signature at the end of a quoted letter, uses the same span.

**Page markers.** Keep exactly one `[N]{#v1pN .pagenum}` per page. Put it
right before the first word of page N. If a word is broken across the page
break, put the marker after the whole word: `...the money-of-account[4]{#v1p4 .pagenum} is the...`.
Never delete or renumber markers. If one is misplaced, move it.

**Footnotes.**
- References look like `[^v1p6n1]` (volume 1, page 6, note 1). Each one must
  sit exactly where the reference mark is in the scan: after the word or the
  punctuation, as printed, with no space before it.
- The definitions (`[^v1p6n1]: text`) are at the end of the file. Check each
  one's text against the scan. That includes the part that continues onto
  the next page, which the OCR often garbled.
- Footnotes marked * or † in the original still use this label scheme. If a
  page has a footnote the OCR missed, add a reference and a definition with
  the next free number for that page. If the OCR invented one (from an
  equation, say), remove it. Keep the definitions in page order.

**Block quotations** (set in smaller type in the scan) start with `> `, one
`>` block per quoted paragraph. A paragraph that only quotes a line or two
inline keeps the quotation inline.

**Section headings** are `## (i.) Title {.unnumbered}`, using the wording
printed in the text. Sub-sections in Ch. 8 are `###` and `####`.

## Mathematics

- Inline symbols go in `$...$`: `$E$`, `$I'$`, `$S$`, `$W_1$`, `$Q_2$`,
  `$\Pi$`, `$P'$`, `$M_1 V_1$`, `$e$`, `$r$`. Do this everywhere a symbol is
  used, prose included ("so that $E - S$ measures ...").
- Keynes's multiplication point "P . R" is `$P \cdot R$`.
- Minus signs in formulas are `-` inside math, never an en- or em-dash.
- Numbered equations on their own line: `\tag{i.}` with Keynes's label.

  ```
  $$
  P = \frac{E}{O} + \frac{I' - S}{R}, \tag{i.}
  $$
  ```

- Several lines aligned on `=`, with labels on some: `aligned` with a label
  column.

  ```
  $$
  \begin{aligned}
  P &= W_1 + \frac{I' - S}{R} && \text{(ii.)} \\[1ex]
    &= \frac{1}{e} \cdot W + \frac{I' - S}{R} && \text{(iii.)}
  \end{aligned}
  $$
  ```

- Put a blank line before and after every `$$` block. Words that continue the
  sentence after an equation ("which is the first of our Fundamental
  Equations.") start a new block.
- Use only standard LaTeX that MathJax supports: `\frac`, `\cdot`, `\Pi`,
  `\Sigma`, `\sqrt`, `\left( \right)`, `\text{}`, `\quad`, `\aligned`,
  `\tag`. No custom macros.
- Chapter 10 section (i.) (`text/vol1/ch10.qmd`) is the worked example.

## Tables, diagrams and other displayed material

Replace each `::: {.ocr-display}` block, including its HTML comment and code
fence, with a proper reconstruction from the scan:

- **Tables**: Markdown pipe tables. Copy every heading, figure, unit and
  footnote exactly; keep blank cells blank. A title printed above the table
  goes before it as a plain paragraph (bold if bold in the scan). Notes
  printed under the table become a normal paragraph after it. If a table is
  too complex for a pipe table (spanning headers, say), flatten the header
  ("1913 — Jan.") rather than lose information.
- **Diagrams** (e.g. the trees in Ch. 1): a Mermaid flowchart that gives the
  same relationships.

  ````
  ```{mermaid}
  flowchart TD
    A[Money-of-Account] --> B[Money-Proper]
    A --> C[Acknowledgments of Debt]
  ```
  ````

- **Lists and schedules** set out on separate lines in the scan (numbered
  points, "I. ... II. ...") become Markdown lists, or line blocks (`| `) when
  their layout matters.
- Delete the yellow-block wrapper only once its content has been rebuilt.
  Pieces of displayed material often leaked into the neighbouring paragraph
  or into a `>` quote, so remove those leftovers.

## When you can't resolve something

Leave the best reading in the text, followed by an HTML comment:
`<!-- CHECK p. 57: figure in 3rd column, 2nd row unclear (1.37 or 1.57?) -->`.
List every CHECK in your report. Use CHECK only for real doubt, not for
things the scan settles.

## Decisions made while proofreading Volume I

- **Chapter and section titles** follow the wording printed at the head of the
  chapter or section, not the Contents (e.g. Ch. 12 "A Further Elucidation of
  the Distinction between Savings and Investment"; Ch. 16 "… a Disequilibrium
  of Purchasing Power").
- **A footnote on a chapter title** can't go in the `#` heading, because it
  leaks into the sidebar and the page title. Put the reference in a div
  straight after the heading:

  ```
  # The Theory of Comparisons of Purchasing Power {#ch-8}

  ::: {.title-note}
  [^v1p95n1]
  :::
  ```

- **Sub-notes** (\*, †, ‡ inside another footnote): Pandoc can't nest notes, so
  put them inside the parent note as indented extra paragraphs.
- **Decimal points**: the 1930 type uses a raised point (110·6). Write an
  ordinary full stop (110.6).
- **Fractions in text**: use the Unicode characters ½ ¼ ¾ ⅛ where printed that
  way. Use `$\frac{7}{16}$` for others.
- **Literal dollar signs** must be escaped as `\$` (e.g. `\$4.76½`).
- **Paragraphs that begin "(1) ", "(a) ", "I. " or "A. "** must escape the
  first character (`\(1) …`, `I\. …`), or Pandoc turns them into a list.
- **Hanging-indent schedules and definition layouts** ("$a =$ …", the (i.)–(iv.)
  cases): use a line block (`| `). Use a Markdown list only for a real
  numbered list in running text.
- **Graphs and curves** (Ch. 20, Figs. 1–3) are small inline SVGs in a raw
  HTML block. Use Mermaid only for tree diagrams.
- **Upright (roman) symbols** that the scan sets differently from italic ones
  in the same formula: use `\mathrm{}` (Ch. 6 "PT = MV", Ch. 8).
- **Misprints in the 1930 text** ("entrepeneurs", "from a a reduction")
  are kept as printed and marked `[entrepeneurs]{.sic .query corr="entrepreneurs"}`
  (add `note="..."` if the reading needs a word of explanation). The editor
  decides whether each is in the plates (drop `.query`) or a fault of the
  printing or scan (replace the span by the corrected text). Then run
  `python3 scripts/misprints.py` to rebuild `review/MISPRINTS.md` and the
  Transcriber's Note.
- **A hyphen at a line end** may belong to the word or only to the line
  break. Settle it from the same word printed mid-line elsewhere in the
  Treatise, including the Index. Failing that, use Keynes's other books, the
  *Economic Consequences of the Peace* and the *General Theory*. With no
  evidence, keep the hyphen. NOTES.md lists the cases settled so far
  ("Under-consumption", "inter-allied", "kick-back" with the hyphen;
  "middlemen", "extraordinary" closed up).
- **Damaged or badly printed type, and faults in the scan** (a broken sort, a
  mark that failed to ink, a smudge, a crease that distorts the page) are a
  different case: print what the sense requires, with no note. Such faults may
  come from the printing or from this copy, not from the setting, and other
  copies may not have them. Examples:
  - i.19: the comma in "partly due, I think," prints as a full stop.
  - i.268: a smudged subscript is read as $M_3$.
  - i.359: "willhave" is restored to "will have". The letters are out of line
    and the line falls short of the margin, which points to a crease, not a
    missing space in the type.

## Volume II notes

- Page scans are `source/pages/v2/pNNN.png`. `pagezoom.py 2 PAGE TOP BOTTOM`
  takes printed page numbers and finds the right scan through
  `source/v2-pagemap.json`. Never use seq numbers.
- Footnote labels are `[^v2pNNNnK]` and page markers `[N]{#v2pN .pagenum}`.
- Many yellow blocks are statistical tables, often split into several blocks
  (one per column or row group). Rebuild each table once, from the scan, as a
  single pipe table, and delete all of its fragments.
- **The Index** (`text/vol2/keynes-index.qmd`): check each entry against the
  scans (pp. 409–424).
  - Main entries are `- text` and sub-entries are `    - text`. Join turnover
    lines into their entry.
  - Keep "*see*" and "*See also*" in italics and "—*continued*" headings as
    printed.
  - Check every page number. The links are generated from
    `[ii. 105](ch28.qmd#v2p105)` patterns; a corrected number needs its link
    target corrected too (vol1 targets are `../vol1/chNN.qmd#v1pNNN`).
  - Then run `python3 -I scripts/check.py 2` and render to confirm that
    nothing broke.

## Decisions made while proofreading Volume II

- **Negative figures in tables** use the true minus sign "−", not a hyphen.
- **Ditto marks** in tables are ",," as printed (not „).
- **Flattened spanning headers** join their levels with " — "; indented row
  labels in tables use `&emsp;`.
- **Run-in numbered sections** ("1. *England*.—As a result …") stay run-in
  paragraphs (escaped `1\. *England*.—`). Only numbered sections printed as
  separate, centred headings (e.g. Ch. 24 "2. *The United States*") are
  `###` headings.
- **Labels printed without a full stop**, "(i)" or "(vi)", are kept so.
- **Redrawn charts** get a bracketed `.ed-note` under them saying they are
  redrawn and approximate.
- **Tables that interrupt a paragraph** in the print go after the paragraph,
  so the paragraph stays whole.
