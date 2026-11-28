"""Build text/vol2/keynes-index.qmd from the OCR of Keynes's Index (v.2 pp. 409–424).

The Index is set in two columns. Each column is rebuilt separately from the
PDF word boxes to get each line's indentation, which distinguishes:
  main entries (flush), sub-entries (indented about 1 em),
  turnover lines (indented about 2 ems; joined to the line before).
The text itself comes from the OCR text files, aligned to those lines.
Every page reference ("i. 172 n.", "ii. 122-4") becomes a link to the page
anchor (#v1p172) in the chapter that contains it.

Run from the project root:  python3 -I scripts/build_index.py
Like build.py, it leaves the file alone once its status is no longer 'ocr'.
"""

import importlib
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.path.dirname(HERE)

import build  # noqa: E402
from layout import read_pages, group_lines, line_text  # noqa: E402

S1 = importlib.import_module("structure_v1")
S2 = importlib.import_module("structure_v2")


def chapter_ranges(S, vol):
    chs = [(c[0], c[2]) for b in S.BOOKS for c in b[3]]
    out = []
    for i, (n, start) in enumerate(chs):
        end = chs[i + 1][1] - 1 if i + 1 < len(chs) else S.LAST_PAGE
        out.append((start, end, f"ch{n:02d}.qmd"))
    return out


RANGES = {1: chapter_ranges(S1, 1), 2: chapter_ranges(S2, 2)}


def chapter_file(vol, page):
    for start, end, f in RANGES[vol]:
        if start <= page <= end:
            return f
    # a Book title page or similar: use the next chapter
    for start, end, f in RANGES[vol]:
        if start > page:
            return f
    return None


def link_refs(text):
    """Turn 'i. 172 n., 175' / 'ii. 122-4' into links to page anchors."""
    def vol_group(m):
        vol = 1 if m.group(1) == "i" else 2
        nums = m.group(2)

        prev = [0]

        def one(n):
            first = int(n.group(1))
            # Keynes abbreviates consecutive pages as "358, 9" (= 358–9): a
            # shorter number below the previous one takes the previous one's
            # leading digits
            digits = n.group(1)
            if prev[0] and first < prev[0] and len(digits) < len(str(prev[0])):
                p = str(prev[0])
                first = int(p[: len(p) - len(digits)] + digits)
            prev[0] = first
            f = chapter_file(vol, first)
            if not f:
                return n.group(0)
            href = (f"../vol1/{f}" if vol == 1 else f) + f"#v{vol}p{first}"
            return f"[{n.group(0)}]({href})"
        return f"{m.group(1)}. " + re.sub(r"(\d{1,3})(?:[–-]\d{1,3})?", one, nums)

    # a run of page numbers after "i." / "ii.", each optionally followed by
    # "n.", "f." or "ff.", separated by commas
    return re.sub(r"(?<![A-Za-z])(ii|i)\.\s*((?:\d{1,3}(?:[–-]\d{1,3})?(?:\s*(?:n|ff?)\.)?(?:,\s*(?=\d))?)+)",
                  vol_group, text)


def locate(tl, words, mid):
    """Find each OCR text line's first word among the PDF word boxes, keeping
    reading order (down the left column, then down the right)."""
    nw = [build.norm(w.text) for w in words]
    prev = None
    for l in tl:
        l.col = None
        toks = [t for t in (build.norm(x) for x in l.text.split()) if t][:2]
        if not toks:
            continue

        def match(a, b):
            return a == b or (len(b) >= 4 and len(a) >= 4 and a[:4] == b[:4])
        best = None
        for i, w in enumerate(words):
            if not match(nw[i], toks[0]):
                continue
            col = 0 if w.x0 < mid else 1
            sc = 0.0
            if len(toks) > 1:
                if any(abs(v.y1 - w.y1) < 4 and -1 <= v.x0 - w.x1 < 20 and match(nw[j], toks[1])
                       for j, v in enumerate(words)):
                    sc += 2
            if prev:
                pc, py = prev
                if col == pc and w.y1 > py - 1:
                    sc += 2 - min(1.5, (w.y1 - py) / 30)
                elif col > pc:
                    sc += 0.5
                else:
                    sc -= 3
            if best is None or sc > best[0]:
                best = (sc, w, col)
        if best:
            l.x0 = best[1].x0
            l.col = best[2]
            prev = (best[2], best[1].y1)


def column_lines(words, left):
    mid = 0.5 * (max(w.x1 for w in words) + min(w.x0 for w in words))
    ws = [w for w in words if (w.x0 < mid) == left]
    lines = group_lines(ws)
    for ln in lines:
        ln.text = line_text(ln)
    return lines


def main():
    pdf_pages = read_pages(os.path.join(ROOT, "source", "bbox", "v2.html"))
    first, last = S2.INDEX_PAGES
    entries = []      # [level, text, page_mark or None]
    report = []
    all_text = []
    for page in range(first, last + 1):
        seq = S2.PAGE_MAP[page]
        tl = [build.TLine(x, seq) for x in build.load_txt(2, seq)]
        folio = str(page)
        tl = [l for l in tl if not re.fullmatch(r"INDEX|A TREATISE ON MONEY|%s|INDEX\s+%s|%s\s+A TREATISE ON MONEY" % (folio, folio, folio), l.text.strip())
              and not build.JUNK_LINE.match(l.text)]
        words = [w for w in pdf_pages[seq][2] if build.norm(w.text)]
        mid = 0.5 * (max(w.x1 for w in words) + min(w.x0 for w in words))
        locate(tl, words, mid)
        margins = []
        for c in (0, 1):
            xs = sorted(l.x0 for l in tl if l.x0 is not None and l.col == c)
            margins.append(xs[len(xs) // 5] if xs else 0)
        mark = page
        for l in tl:
            if l.x0 is None:
                level = None
            else:
                off = l.x0 - margins[l.col]
                level = 0 if off < 4 else (1 if off < 18 else "turn")
            t = l.text.strip()
            if level is None:
                # unaligned: guess from the text
                level = "turn" if entries and (entries[-1][1].endswith("-") or not re.search(r"(\d|n\.|ff\.|\))$", entries[-1][1])) and t[:1].islower() else (1 if t[:1].islower() else 0)
                report.append(f"p. {page}: no layout for {t[:50]!r}; guessed {level}")
            if level == "turn" and entries:
                prev = entries[-1][1]
                if prev.endswith("-") and re.match(r"[a-z]", t) and not re.search(r"\d-$", prev):
                    a = re.search(r"([A-Za-z]+)-$", prev)
                    b = re.match(r"[a-z]+", t)
                    if a and b and build_lex.known(a.group(1) + b.group(0)):
                        entries[-1][1] = prev[:-1] + t
                    else:
                        entries[-1][1] = prev + t
                elif prev.endswith("-"):
                    entries[-1][1] = prev + t
                else:
                    entries[-1][1] = prev + " " + t
                continue
            if level == "turn":
                level = 0
            entries.append([level, t, mark])
            mark = None
            all_text.append(t)
    # write
    out = ["---", "status: ocr  # set to 'in-progress' or 'proofread' once edited by hand;",
           "              # scripts/build_index.py only regenerates the file while its status is 'ocr'",
           "---", "", "# Index {.unnumbered}", "",
           "::: {.book-index}", ""]
    for level, text, mark in entries:
        t = build.tidy(text)
        t = t.replace("п.", "n.")
        t = re.sub(r"(?<=\d)-(?=\d)", "–", t)
        t = re.sub(r"-continued$", "—*continued*", t)
        t = re.sub(r"\bsee\b", "*see*", t)
        t = re.sub(r"\bSee also\b", "*See also*", t)
        t = build.md_escape(t).replace("\\*", "*")
        t = link_refs(t)
        pm = f"[{mark}]{{#v2p{mark} .pagenum}} " if mark else ""
        indent = "    " if level == 1 else ""
        out.append(f"{indent}- {pm}{t}")
    out += ["", ":::", ""]
    target = os.path.join(ROOT, "text", "vol2", "keynes-index.qmd")
    if os.path.exists(target):
        m = re.search(r"^status:\s*(\S+)", open(target, encoding="utf-8").read(400), re.M)
        if m and m.group(1) != "ocr":
            print(f"left alone: index.qmd ({m.group(1)})")
            return
    with open(target, "w", encoding="utf-8") as f:
        f.write("\n".join(out))
    nrefs = sum(len(re.findall(r"\]\([^)]*#v\dp", "\n".join(out))) for _ in [0])
    print(f"wrote {len(entries)} entries ({sum(1 for e in entries if e[0] == 0)} main), {nrefs} linked page references")
    with open(os.path.join(ROOT, "build-report-index.md"), "w") as f:
        f.write("# Index build report\n\n" + "".join(f"- {r}\n" for r in report))
    print(f"{len(report)} report items")


build_lex = None

if __name__ == "__main__":
    pages = []
    build_lex = build.Lexicon("\n".join(open(os.path.join(ROOT, "source", "v2", f), encoding="utf-8").read()
                                       for f in os.listdir(os.path.join(ROOT, "source", "v2")) if f.endswith(".txt")))
    main()
