"""Convert HathiTrust OCR of A Treatise on Money into Quarto chapter files.

Inputs (per volume):
  source/v1/NNNNNNNN.txt     page-by-page OCR text (HathiTrust "Text (.zip)")
  source/bbox/v1.html        word boxes from the PDF (pdftotext -bbox)
  scripts/structure_v1.py    chapters and sections, from the printed Contents

Outputs:
  text/vol1/chNN.qmd         one file per chapter
  text/preface.qmd
  _quarto.yml                chapter list between the GENERATED markers
  build-report-v1.md         lines the script could not handle confidently

Run from the project root:  python3 -I scripts/build.py 1
"""

import collections
import difflib
import importlib
import os
import re
import sys
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.path.dirname(HERE)

from layout import read_pages, page_lines  # noqa: E402

# --------------------------------------------------------------------------
# Character clean-up

HOMOGLYPHS = str.maketrans({
    # Cyrillic and Greek letters that OCR uses for Latin ones
    "а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x",
    "і": "i", "ј": "j", "ѕ": "s", "к": "k", "в": "B", "т": "T", "м": "M", "н": "H",
    "А": "A", "В": "B", "Е": "E", "К": "K", "М": "M", "Н": "H", "О": "O",
    "Р": "P", "С": "C", "Т": "T", "Х": "X", "І": "I", "Ј": "J", "Ѕ": "S",
    "Ι": "I", "Ο": "O", "Α": "A", "Β": "B", "Ε": "E", "Κ": "K", "Μ": "M",
    "Ν": "N", "Ρ": "P", "Τ": "T", "Χ": "X", "Ζ": "Z", "ο": "o",
    "ﬁ": "fi", "ﬂ": "fl", "ﬀ": "ff", "ﬃ": "ffi", "ﬄ": "ffl",
    "­": "-",
})

SUPER = {"¹": "1", "²": "2", "³": "3", "⁴": "4", "⁵": "5", "⁶": "6", "⁷": "7", "⁸": "8", "⁹": "9"}

# Lines that are only debris from curly quotes, accents, specks.
JUNK_LINE = re.compile(r"^[\s6699'\"‘’“”‚„,.·•\-_~|دو]{1,4}$")


def clean_chars(s):
    s = unicodedata.normalize("NFC", s).translate(HOMOGLYPHS)
    s = s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    return s.rstrip()


# --------------------------------------------------------------------------
# Loading and aligning

def norm(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def load_txt(vol, seq):
    path = os.path.join(ROOT, "source", f"v{vol}", f"{seq:08d}.txt")
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        return [clean_chars(l) for l in f.read().split("\n") if l.strip()]


class TLine:
    """A text line from the OCR text file, with layout attributes from the PDF."""

    __slots__ = ("text", "x0", "x1", "size", "base", "kind", "para", "seq", "col")

    def __init__(self, text, seq):
        self.text = text
        self.seq = seq
        self.x0 = self.x1 = self.size = self.base = None
        self.kind = "body"
        self.para = False

    def __repr__(self):
        return f"<{self.kind}{' P' if self.para else ''} x0={self.x0} sz={self.size} {self.text!r}>"


def align(tlines, plines):
    """Give each text line the attributes of the best-matching PDF line (in order)."""
    pn = [norm(p.text) for p in plines]
    j = 0
    for t in tlines:
        nt = norm(t.text)
        if not nt:
            continue
        best, bestr = None, 0.0
        for k in range(j, min(j + 6, len(plines))):
            if not pn[k]:
                continue
            r = difflib.SequenceMatcher(None, nt, pn[k], autojunk=False).ratio()
            # a PDF line may contain the text line (header pieces merged)
            if nt in pn[k] and len(nt) >= 3:
                r = max(r, 0.8)
            if r > bestr:
                best, bestr = k, r
        if best is not None and bestr >= 0.55:
            p = plines[best]
            t.x0, t.x1, t.size, t.base = p.x0, p.x1, p.size, p.baseline
            j = best + 1 if bestr > 0.8 else best


# --------------------------------------------------------------------------
# Page furniture

HEADER_BITS = re.compile(
    r"^(?:\d{1,3}\.?|[ivxlc]{1,7}\.?|[IVXLC]{1,7}\.?|A TREATISE ON MONEY|PREFACE|CONTENTS|"
    r"(?:BK|CH|Bk|Ch|OH|OB|CB|BE|BX|bk|ch|cH|Вк|ВК)\s*\.?\s*[IVXLC0-9lΙ|ıшШiIoПпI1]{1,6}\.?)(?:\s+|$)"
)


def strip_header(lines, expect_page):
    """Remove the running head (page number, BK./CH., running title) from the top."""
    removed = []
    i = 0
    has_folio = False
    while i < min(len(lines), 4):
        t = lines[i].text.strip()
        if lines[i].base is not None and lines[i].base > 80:
            break
        if re.match(r"^(CHAPTER|BOOK)\b", t):
            break
        if t.startswith("("):
            break
        rest = t
        changed = True
        while changed and rest:
            changed = False
            m = HEADER_BITS.match(rest)
            if m:
                if re.fullmatch(r"\d{1,3}\.?|[ivxlc]{1,7}|A TREATISE ON MONEY|(?:BK|CH).*", m.group(0).strip()):
                    has_folio = True
                rest = rest[m.end():].strip()
                changed = True
        if rest == "" or (has_folio or i > 0) and re.fullmatch(r"[A-Z0-9 '\"\-,.;:()&]+", rest) and len(rest) < 70:
            removed.append(lines[i].text)
            i += 1
            continue
        if re.fullmatch(r"[A-Z][A-Z '\"\-,.;:()&]+", t) and (lines[i].base is not None and lines[i].base < 75):
            removed.append(lines[i].text)
            i += 1
            continue
        break
    return lines[i:], removed


def strip_footer(lines):
    """Remove signature marks (VOL. I / B) and bottom folios on chapter openings."""
    removed = []
    while lines:
        t = lines[-1].text.strip()
        if re.fullmatch(r"VOL\.?\s*[IΙ1l]+\.?(\s+\d?\s?[A-Z]{1,2}\*?)?", t) \
                or re.fullmatch(r"[A-Z]{1,2}\s?\d?\*?|\d\s?[A-Z]{1,2}\*?", t) \
                or re.fullmatch(r"\d{1,3}|[ivxl]{1,6}", t):
            removed.append(lines.pop().text)
            continue
        break
    return lines, removed


# --------------------------------------------------------------------------
# Classification of lines on a page

FOOTNOTE_START = re.compile(r"^(?:([1-9])\s|([¹²³⁴⁵⁶⁷⁸⁹])\s?|(\*|†|•)\s)")


def body_margin(lines):
    xs = sorted(l.x0 for l in lines if l.x0 is not None and l.size and l.size >= 9)
    if not xs:
        return None
    # the left margin is the lowest dense cluster of x0
    cnt = collections.Counter(round(x / 2) * 2 for x in xs)
    common = [x for x, c in cnt.items() if c >= max(2, len(xs) // 6)]
    return min(common) if common else xs[len(xs) // 2]


def classify(lines, prev_fn_open):
    """Mark lines as body / quote / footnote / display, and paragraph starts.

    Returns (body_lines, footnotes, fn_continuation) where footnotes is a list of
    (marker, [lines]) and fn_continuation is a list of lines continuing the
    previous page's last footnote.
    """
    sizes = [l.size for l in lines if l.size]
    body_size = sorted(sizes)[len(sizes) // 2] if sizes else 11
    # body type measures about 10.5-12 units in the PDF, footnotes 7-8
    small = lambda l: l.size is not None and l.size < 9.4

    # Footnote zone: trailing run of small-type lines.
    k = len(lines)
    while k > 0 and (small(lines[k - 1]) or lines[k - 1].size is None):
        k -= 1
    # the zone must start with a small-type line
    while k < len(lines) and not small(lines[k]):
        k += 1
    zone = lines[k:]
    # A trailing small block that does not start a footnote and isn't a continuation
    # is a quotation that happens to end the page; keep it in the body.
    if zone and not FOOTNOTE_START.match(zone[0].text) and not prev_fn_open:
        # look for the first footnote start inside the zone
        starts = [i for i, l in enumerate(zone) if FOOTNOTE_START.match(l.text)]
        if starts:
            k += starts[0]
            zone = lines[k:]
        else:
            k = len(lines)
            zone = []
    body = lines[:k]

    continuation = []
    footnotes = []
    cur = None
    for l in zone:
        m = FOOTNOTE_START.match(l.text)
        if m:
            marker = m.group(1) or SUPER.get(m.group(2) or "", None) or m.group(3)
            if marker == "•":
                marker = "*"
            cur = (marker, [l.text[m.end():].strip()])
            footnotes.append(cur)
        elif cur is None:
            continuation.append(l.text)
        else:
            cur[1].append(l.text)

    # Body: paragraph starts and display lines
    margin = body_margin(body)
    lens = sorted(len(l.text) for l in body if l.kind == "body")
    full = lens[int(len(lens) * 0.7)] if lens else 50
    # block quotations are indented as a whole: measure their paragraph
    # indents from the quotation's own left edge
    for l in body:
        toks = l.text.split()
        nums = [t for t in toks if re.search(r"\d", t) and re.fullmatch(r"[\d.,·*†%()£$\-–½¼¾⅛]+", t)]
        if (len(nums) >= 2 and len(nums) >= 0.5 * len(toks)) or \
                (len(toks) == 1 and nums and len(l.text) <= 8):
            # a row of figures (or a lone figure/year): part of a table
            l.kind = "display"
            l.para = True
        elif small(l):
            l.kind = "quote"
    qmargin = {}
    i = 0
    while i < len(body):
        if body[i].kind == "quote":
            j = i
            while j < len(body) and body[j].kind == "quote":
                j += 1
            xs = [l.x0 for l in body[i:j] if l.x0 is not None]
            m = min(xs) if xs else None
            for k in range(i, j):
                qmargin[k] = m
            i = j
        else:
            i += 1
    for idx, l in enumerate(body):
        if l.kind == "display":
            continue
        if l.kind == "quote":
            qm = qmargin.get(idx)
            prev_quote = idx > 0 and body[idx - 1].kind == "quote"
            l.para = (not prev_quote) or (qm is not None and l.x0 is not None and l.x0 - qm >= 5)
            continue
        if l.x0 is None or margin is None:
            continue
        off = l.x0 - margin
        if 6 <= off <= 24:
            l.para = True
        elif off > 24:
            if len(l.text) >= 0.85 * full:
                # a full-width line: the PDF grouping was off, treat as prose
                continue
            l.kind = "display" if l.kind == "body" else l.kind
            l.para = True
    return body, footnotes, continuation


# --------------------------------------------------------------------------
# Joining lines into paragraphs

FUNCTION_WORDS = set("""
the a an is are was were be been being which that now like by not and or but as in to for
with it its i.e. e.g. namely whilst while when where if so this these those they we he she
at on from no nor though although because has have had may might can could would should will
shall there then than what who whose more less even only also viz just all both each some such
partly mainly perhaps indeed therefore however unless until after before since let one his her
our their my you your how why let us me him them do does did yet still much many most very
""".split())

PREFIXES = {"non", "re", "co", "pre", "self", "semi", "quasi", "ultra", "inter", "anti", "post",
            "sub", "over", "under", "counter", "half", "ex", "pro", "neo", "super", "mid", "extra"}

KEEP_HYPHEN_SECOND = {"day", "morrow", "night", "called", "known", "product", "out"}


class Lexicon:
    def __init__(self, all_text):
        words = re.findall(r"[A-Za-z]+(?:-[A-Za-z]+)*", all_text)
        self.solid = collections.Counter()
        self.hyph = collections.Counter()
        for w in words:
            if "-" in w:
                parts = w.split("-")
                for a, b in zip(parts, parts[1:]):
                    self.hyph[(a.lower(), b.lower())] += 1
            else:
                self.solid[w.lower()] += 1
        self.dict = set()
        for p in ("/usr/share/dict/words",):
            if os.path.exists(p):
                with open(p) as f:
                    self.dict.update(w.strip().lower() for w in f)

    def known(self, w):
        w = w.lower()
        if self.solid[w] > 0:
            return True
        return any(c in self.dict for c in self.variants(w))

    def is_word(self, w):
        """A real word (not a fragment such as 'identi' or 'com')."""
        w = w.lower()
        return self.solid[w] >= 2 or (len(w) >= 4 and self.known(w))

    @staticmethod
    def variants(w):
        out = {w}
        # British -ise/-our/-tre spellings
        for a, b in (("is", "iz"), ("our", "or"), ("tre", "ter"), ("lled", "led"), ("lling", "ling")):
            if a in w:
                out.add(w.replace(a, b))
        more = set()
        for v in out:
            more.add(v)
            for suf, rep in (("ies", "y"), ("ied", "y"), ("es", ""), ("s", ""), ("ed", ""), ("ed", "e"),
                             ("d", ""), ("ing", ""), ("ing", "e"), ("ly", ""), ("ily", "y"), ("ally", ""),
                             ("ations", "e"), ("ation", "e"), ("ations", ""), ("ation", ""), ("ness", ""),
                             ("ment", ""), ("ments", ""), ("ity", ""), ("ities", "ity"), ("ers", ""), ("er", ""),
                             ("ers", "e"), ("er", "e"), ("ive", "e"), ("al", ""), ("ally", "al")):
                if v.endswith(suf) and len(v) - len(suf) >= 3:
                    more.add(v[: -len(suf)] + rep)
        return more


def is_emdash(a, b):
    """Is the '-' between word fragments a and b an em-dash rather than a hyphen?"""
    if not a or not b:
        return True
    if a[-1] in ")\"'.,;:!?" or b[0] in "(\"'":
        return True
    aw = re.sub(r"[^A-Za-z]", "", a.split()[-1] if a.split() else a)
    bw = re.match(r"[A-Za-z.]+", b)
    bw = bw.group(0) if bw else ""
    if aw.lower() in PREFIXES:
        return False
    if bw.lower().rstrip(".") in KEEP_HYPHEN_SECOND:
        return False
    if bw.lower() in FUNCTION_WORDS or bw.lower().rstrip(".") in FUNCTION_WORDS:
        return True
    if bw[:1].isdigit() or aw[-1:].isdigit():
        return False
    return False


def fix_inline_dashes(s):
    """Turn hyphens that are really em-dashes into em-dashes, within one line."""
    # dash at start of line, or with a space on one side
    # OCR sometimes spaces a hyphen: "Member Bank - Money"
    s = re.sub(r"(?<=[a-z]) - (?=[A-Z][a-z])", "-", s)
    s = s.replace("B.c.", "B.C.").replace("A.d.", "A.D.")
    s = re.sub(r"^-(?=[A-Za-z(\"'])", "—", s)

    def rep(m):
        a, b, after = m.group(1), m.group(2), m.group(3)
        if after:  # b is the middle of a chain: up-to-date, money-of-account
            return a + "-"
        return a + ("—" if is_emdash(a, b) else "-")

    s = re.sub(r"([A-Za-z)\"'.,;:?!]+)-(?=([A-Za-z(\"'][A-Za-z]*)(-[A-Za-z])?)", rep, s)
    # numeric ranges: 1914-18, pp. 294-296
    s = re.sub(r"(?<=\d)-(?=\d)", "–", s)
    return s


def join_lines(lines, lex, report, where):
    """Join a list of line strings into one paragraph string."""
    out = ""
    for raw in lines:
        t = raw.strip()
        # a page-break sentinel at the start of the line is moved past the
        # first word, so that hyphenation across the page break still works
        pm = re.match(r"(⁣PAGE\d+⁣)\s*", t)
        sentinel = ""
        if pm and out:
            sentinel = pm.group(1)
            t = t[pm.end():]
        if not out:
            out = t
            continue
        if out.endswith("-") and not out.endswith("--"):
            stem = out[:-1]
            a = re.search(r"([A-Za-z]+)$", stem)
            b = re.match(r"([A-Za-z]+)(-[A-Za-z])?", t)
            chain = bool(b and b.group(2))
            a = a.group(1) if a else ""
            b = b.group(1) if b else ""
            prev_char = stem[-1:] if stem else ""
            hy, so = lex.hyph[(a.lower(), b.lower())], lex.solid[(a + b).lower()]
            if prev_char in ")\"'" or not a or not b:
                sep = "—"
            elif b[0].islower() and lex.known(a + b) and so >= hy:
                sep = ""
            elif chain or (b[0].isupper() and not b.isupper()):
                # money-|of-account, Bank-|Money: compounds keep the hyphen
                sep = "-"
            elif hy > 0:
                sep = "-"
            elif b.lower() in FUNCTION_WORDS:
                sep = "—"
            elif lex.is_word(a) and lex.is_word(b):
                # two real words: most likely a compound, but could be an em-dash
                sep = "-"
                report.append(f"{where}: line-end '{a}-{b}' kept as hyphen (compound or em-dash?)")
            else:
                sep = ""
                report.append(f"{where}: joined uncertain hyphenation '{a}-{b}' -> '{a + b}'")
            joined, rest = stem + sep, t
            if sentinel:
                # a word broken across the page break: mark the page after the whole word
                m = re.match(r"[^\s,.;:)]*", rest)
                rest = rest[:m.end()] + sentinel + rest[m.end():]
                sentinel = ""
        elif out.endswith("—") or t.startswith("—"):
            joined, rest = out, t
        else:
            joined, rest = out + " ", t
        if sentinel:
            # the page starts with this word
            rest = sentinel + rest
        out = joined + rest
    return out


SMALL_WORDS = {"of", "the", "and", "or", "to", "in", "a", "an", "between", "as", "for", "on", "by",
               "due", "at", "from", "with", "under", "is"}


def title_case(caps, like=""):
    """Title-case a heading printed in capitals, borrowing the casing of the
    same words in `like` (the Contents form) where possible."""
    known = {}
    for w in re.findall(r"[A-Za-z']+", like):
        known.setdefault(w.lower(), w)
    words = caps.lower().split()
    out = []
    for i, w in enumerate(words):
        core = re.sub(r"[^a-z'-]", "", w)
        parts = core.split("-")
        if i > 0 and w in SMALL_WORDS:
            out.append(w)
        elif core and all(p in known for p in parts if p):
            cased = "-".join(known[p] if p else p for p in parts)
            if i == 0:
                cased = cased[:1].upper() + cased[1:]
            out.append(w.replace(core, cased))
        elif i > 0 and w in SMALL_WORDS:
            out.append(w)
        else:
            out.append("-".join(re.sub(r"[a-z]", lambda m: m.group(0).upper(), p, count=1)
                                for p in w.split("-")))
    return " ".join(out)


def tidy(s):
    s = re.sub(r"\s+([,.;:?!)])", r"\1", s)
    s = re.sub(r"\(\s+", "(", s)
    s = re.sub(r"\s{2,}", " ", s)
    s = s.replace(" ,", ",")
    return s.strip()


# --------------------------------------------------------------------------
# Markdown escaping

def md_escape(s):
    # protect characters Pandoc would interpret
    s = s.replace("\\", "\\\\")
    s = re.sub(r"(?<!\{\^)\*", r"\\*", s)
    s = s.replace("_", r"\_")
    s = s.replace("$", r"\$")  # dollars, not maths
    s = re.sub(r"^(\d+)\. ", r"\1\\. ", s)
    # Pandoc's fancy_lists would turn "(1) ...", "(a) ...", "I. ...", "B. ..." into lists
    s = re.sub(r"^\((\w{1,4})\) ", r"\\(\1) ", s)
    s = re.sub(r"^([IVXLC]+|[A-Za-z])\. ", r"\1\\. ", s)
    s = re.sub(r"^([#>+\-]) ", r"\\\1 ", s)
    s = s.replace("<", "&lt;")
    s = re.sub(r"\[(?!\^)", r"\\[", s)
    s = re.sub(r"(?<!\])\](?!\{)", r"\\]", s)
    return s


# --------------------------------------------------------------------------
# Main


def build(vol):
    S = importlib.import_module(f"structure_v{vol}")
    pdf_pages = read_pages(os.path.join(ROOT, "source", "bbox", f"v{vol}.html"))
    report = []

    page_map = getattr(S, "PAGE_MAP", None)

    def seq_of(page):
        if page_map is not None:
            return page_map.get(page)
        return page + S.SEQ_OFFSET

    # -------- load every page
    pages = {}
    for seq in range(1, len(pdf_pages)):
        t = [TLine(x, seq) for x in load_txt(vol, seq)]
        t = [x for x in t if not JUNK_LINE.match(x.text)
             and not re.match(r"^\[?Continued on (the )?next page", x.text)]
        if seq < len(pdf_pages):
            align(t, page_lines(pdf_pages[seq][2]))
        pages[seq] = t

    # lexicon over all text
    lex = Lexicon("\n".join(l.text for ls in pages.values() for l in ls))

    # -------- chapter map
    chapters = []
    for bnum, btitle, bpage, chs in S.BOOKS:
        for c in chs:
            chapters.append(dict(book=bnum, book_title=btitle, book_page=bpage, num=c[0], title=c[1],
                                 start=c[2], sections=c[3]))
    for i, c in enumerate(chapters):
        nxt = chapters[i + 1] if i + 1 < len(chapters) else None
        if nxt is None:
            c["end"] = S.LAST_PAGE
        else:
            c["end"] = (nxt["book_page"] - 1) if nxt["book"] != c["book"] else nxt["start"] - 1

    # -------- process pages into blocks
    fn_open = False
    last_fn = None
    stream = []  # (page, kind, payload)
    for c in chapters:
        c["blocks"] = []
    for c in chapters:
        blocks = c["blocks"]
        cur_para = None  # dict(kind, lines, page_marks)
        footnotes = []  # (label, text-lines)
        secs = list(c["sections"])
        for page in range(c["start"], c["end"] + 1):
            seq = seq_of(page)
            lines = list(pages.get(seq, []))
            lines, hdr = strip_header(lines, page)
            lines, ftr = strip_footer(lines)
            where = f"p. {page}"
            # chapter opening: drop CHAPTER n and the title lines
            if page == c["start"]:
                i = 0
                while i < len(lines) and not re.match(r"^CHAPTER\b", lines[i].text):
                    i += 1
                if i < len(lines):
                    lines = lines[i + 1:]
                    printed = []
                    while lines and re.fullmatch(r"[A-Z0-9 '\"\-,.;:()&—]+", lines[0].text) \
                            and not lines[0].text.startswith("("):
                        printed.append(lines[0].text)
                        lines = lines[1:]
                    # use the title as printed at the chapter head when its words differ
                    ptitle = re.sub(r"\s+\d$", "", " ".join(printed)).strip()  # drop a footnote mark
                    if ptitle and norm(ptitle) != norm(c["title"]):
                        new = title_case(ptitle, c["title"])
                        report.append(f"Chapter {c['num']}: title printed as '{new}' "
                                      f"(Contents: '{c['title']}'); using the printed form — check its punctuation")
                        c["title"] = new
                else:
                    report.append(f"{where}: could not find CHAPTER heading")
            body, fns, cont = classify(lines, fn_open)
            # footnote continuation from the previous page
            if cont:
                if last_fn is not None:
                    last_fn[1].extend(cont)
                else:
                    report.append(f"{where}: footnote continuation with no open footnote: {cont[0][:50]!r}")
            # register this page's footnotes
            labels = {}
            used_n = set()
            for marker, flines in fns:
                if marker in labels:
                    # OCR misread a footnote number (two 5s on one page, say)
                    new = next(str(i) for i in range(1, 30) if str(i) not in labels)
                    report.append(f"{where}: two footnotes marked {marker}; second treated as {new} — check")
                    marker = new
                if marker.isdigit() and int(marker) not in used_n:
                    n = int(marker)
                else:
                    n = next(i for i in range(1, 30) if i not in used_n)
                used_n.add(n)
                label = f"v{vol}p{page}n{n}"
                labels[marker] = label
                footnotes.append([label, flines])
            if fns:
                last_fn = footnotes[-1]
            elif not cont:
                last_fn = last_fn  # keep: a footnote may run over several pages
            if fns or cont:
                tail = (footnotes[-1][1][-1] if fns else cont[-1]).rstrip()
                fn_open = not re.search(r"[.?!:;)\"']$", tail) or tail.endswith("-")
            else:
                fn_open = False

            # place footnote markers in body text
            found = set()
            for l in body:
                def mark(m):
                    d = m.group(2)
                    key = SUPER.get(d, d)
                    if key in labels and key not in found:
                        found.add(key)
                        return m.group(1) + "{^" + key + "}"
                    return m.group(0)
                l.text = re.sub(r"([A-Za-z.,;:)\"'])([¹²³⁴⁵⁶⁷⁸⁹]|[1-9*](?=\s|$|[,.;:)]))", mark, l.text)
                l.text = re.sub(r"(\s)([¹²³⁴⁵⁶⁷⁸⁹])(?=\s|$)", mark, l.text)
            missing = [k for k in labels if k not in found]
            if missing:
                # attach to the end of the last prose line on the page
                prose = [l for l in body if l.kind in ("body", "quote")] or body
                if prose:
                    for k in missing:
                        prose[-1].text += "{^" + k + "}"
                report.append(f"{where}: footnote marker(s) {', '.join(missing)} not found in text; "
                              f"placed at end of page — check position")
            for l in body:
                l.text = re.sub(r"\{\^([^}]+)\}", lambda m: "{^" + labels.get(m.group(1), m.group(1)) + "}", l.text)

            # rejoin section headings the OCR split over two lines: "(ii.) THE" / "CONSUMPTION STANDARD"
            k = 0
            while k < len(body) - 1:
                a, b = body[k].text, body[k + 1].text
                if re.fullmatch(r"\(?(?:[ivx]+|[1-9a-e6]|[IVX]+)\.?\)?\.?(?:\s+[A-Z0-9'\"\-,.]+)*", a) \
                        and b.isupper() and len(b) < 60 and not re.match(r"^\(", b):
                    body[k].text = a + " " + b
                    del body[k + 1]
                k += 1

            # page marker goes at the start of the first body line of the page
            first = True
            for l in body:
                t = l.text
                # section headings
                hm = None
                if secs:
                    for si, s in enumerate(secs[:2]):
                        label, title, spage = s[0], s[1], s[2]
                        if abs(spage - page) > 1:
                            continue
                        nt = norm(t)
                        cand = norm(label + title)
                        cand2 = norm(title)
                        if t.startswith(label + " ") and t[len(label):].strip().isupper() \
                                and norm(t) != norm(label):
                            hm = (si, s)
                            break
                        bare = norm(re.sub(r"^\(?[\w]{1,5}\.?\)?\.?\s+", "", t))
                        if t.isupper() and len(bare) >= 8 and (cand2.startswith(bare[:max(12, len(bare) - 2)])
                                                               or bare.startswith(cand2[:20])):
                            hm = (si, s)
                            break
                        if len(nt) >= 8 and (cand.startswith(nt[:max(12, len(nt) - 2)]) or nt.startswith(cand[:20])
                                   or (cand2.startswith(nt[:max(12, len(nt) - 2)]) and t.isupper())):
                            hm = (si, s)
                            break
                if hm is not None:
                    si, s = hm
                    secs = secs[si + 1:]
                    if cur_para:
                        blocks.append(cur_para)
                        cur_para = None
                    level = s[3] if len(s) > 3 else 2
                    htitle = s[1]
                    printed = t[len(s[0]):].strip() if t.startswith(s[0]) else ""
                    if printed and printed.isupper() and not norm(s[1]).startswith(norm(printed)):
                        htitle = title_case(printed, s[1])
                        report.append(f"{where}: heading printed as '{htitle}' (Contents: '{s[1]}')")
                    blocks.append(dict(kind="heading", level=level, text=f"{s[0]} {htitle}",
                                       pagemark=page if first else None))
                    first = False
                    l.kind = "skip"
                    continue
                if l.kind == "skip":
                    continue
                # continuation of a wrapped heading line (all caps, right after a heading)
                if blocks and blocks[-1]["kind"] == "heading" and cur_para is None and t.isupper() \
                        and len(t) < 60 and norm(t) in norm(blocks[-1]["text"]):
                    continue
                kind = l.kind
                newpara = l.para or cur_para is None or cur_para["kind"] != kind
                if cur_para and cur_para["kind"] == "display" and kind == "display":
                    newpara = False
                if newpara and cur_para:
                    blocks.append(cur_para)
                    cur_para = None
                if cur_para is None:
                    cur_para = dict(kind=kind, lines=[], marks={}, page=page)
                if first:
                    cur_para["marks"][len(cur_para["lines"])] = page
                    first = False
                cur_para["lines"].append(t)
            if first:
                # page with no body text (e.g. all table) — mark at end
                if cur_para is None:
                    cur_para = dict(kind="body", lines=[], marks={}, page=page)
                cur_para["marks"][len(cur_para["lines"])] = page
        if cur_para:
            blocks.append(cur_para)
        c["footnotes"] = footnotes
        if secs:
            report.append(f"Chapter {c['num']}: section headings not found: " + "; ".join(s[0] + ' ' + s[1] for s in secs))

    # -------- write chapters
    outdir = os.path.join(ROOT, "text", f"vol{vol}")
    os.makedirs(outdir, exist_ok=True)
    files = []
    skipped = []
    for c in chapters:
        fname = f"ch{c['num']:02d}.qmd"
        files.append((c, f"text/vol{vol}/{fname}"))
        out = [f"# {c['title']} {{#ch-{c['num']}}}", ""]
        out.append(f"[{c['start']}]{{#v{vol}p{c['start']} .pagenum}}")
        out.append("")
        first_para = True
        pending_mark = None
        for b in c["blocks"]:
            if b["kind"] == "heading":
                hashes = "#" * b["level"]
                out.append(f"{hashes} {md_escape(b['text'])} {{.unnumbered}}")
                out.append("")
                if b.get("pagemark") and b["pagemark"] != c["start"]:
                    # the page opens with this heading: mark it at the next paragraph
                    pending_mark = b["pagemark"]
                continue
            lines = b["lines"]
            marks = dict(b["marks"])
            if pending_mark and 0 not in marks:
                marks[0] = pending_mark
            pending_mark = None
            # insert page markers as sentinels
            marked = []
            for i, ln in enumerate(lines):
                if i in marks and not (marks[i] == c["start"]):
                    ln = f"⁣PAGE{marks[i]}⁣" + ln
                marked.append(ln)
            if len(lines) in marks:
                marked.append(f"⁣PAGE{marks[len(lines)]}⁣")
            if b["kind"] == "display":
                out.append("::: {.ocr-display}")
                out.append(f"<!-- OCR of displayed material (equation/table/diagram) from p. {b['page']}: "
                           "reconstruct from the page image -->")
                out.append("```")
                for ln in marked:
                    out.append(re.sub(r"\{\^[^}]+\}", "", ln).replace("⁣", " ").replace(" PAGE", " [p. ").strip())
                out.append("```")
                out.append(":::")
                out.append("")
                refs = re.findall(r"\{\^([^}]+)\}", " ".join(marked))
                if refs:
                    out.append(" ".join(f"[^{r}]" for r in refs))
                    out.append("")
                for ln in marked:
                    for pm in re.findall(r"⁣PAGE(\d+)⁣", ln):
                        out.append(f"[{pm}]{{#v{vol}p{pm} .pagenum}}")
                        out.append("")
                continue
            para = join_lines([fix_inline_dashes(x) for x in marked], lex, report, f"p. {b['page']}")
            para = tidy(para)
            para = md_escape(para)
            para = re.sub(r"⁣PAGE(\d+)⁣", lambda m: f"[{m.group(1)}]{{#v{vol}p{m.group(1)} .pagenum}}", para)
            para = re.sub(r"\{\^([^}]+)\}", r"[^\1]", para)
            if first_para:
                # opening words in capitals -> small caps
                para = re.sub(r"^([A-Z][A-Z\-']+(?:\s[A-Z][A-Z\-']+)*)(?=[\s,.;:])",
                              lambda m: f"[{m.group(1).capitalize()}]{{.smallcaps}}", para, count=1)
                first_para = False
            if b["kind"] == "quote":
                out.append("> " + para)
            else:
                out.append(para)
            out.append("")
        if c["footnotes"]:
            for label, flines in c["footnotes"]:
                txt = tidy(join_lines([fix_inline_dashes(x) for x in flines], lex, report, label))
                out.append(f"[^{label}]: {md_escape(txt)}")
                out.append("")
        target = os.path.join(ROOT, f"text/vol{vol}/{fname}")
        if os.path.exists(target):
            head = open(target, encoding="utf-8").read(400)
            m = re.search(r"^status:\s*(\S+)", head, re.M)
            if m and m.group(1) != "ocr":
                skipped.append(f"{fname} ({m.group(1)})")
                continue
        front = ["---", "status: ocr  # set to 'in-progress' or 'proofread' once edited by hand;",
                 "              # scripts/build.py only regenerates files whose status is 'ocr'", "---", ""]
        with open(target, "w", encoding="utf-8") as f:
            f.write("\n".join(front + out).rstrip() + "\n")

    # -------- update _quarto.yml: chapters of every volume built so far
    yml_path = os.path.join(ROOT, "_quarto.yml")
    yml = open(yml_path, encoding="utf-8").read()
    gen = []
    for v in (1, 2):
        if not os.path.isdir(os.path.join(ROOT, "text", f"vol{v}")):
            continue
        SV = importlib.import_module(f"structure_v{v}")
        for bnum, btitle, bpage, chs in SV.BOOKS:
            gen.append(f'    - part: "Book {bnum}. {btitle}"')
            gen.append("      chapters:")
            for ch in chs:
                gen.append(f"        - text/vol{v}/ch{ch[0]:02d}.qmd")

    if os.path.exists(os.path.join(ROOT, "text", "vol2", "keynes-index.qmd")):
        gen.append("    - text/vol2/keynes-index.qmd")
    yml = re.sub(r"# BEGIN GENERATED CHAPTERS\n.*?# END GENERATED CHAPTERS",
                 "# BEGIN GENERATED CHAPTERS\n" + "\n".join(gen) + "\n# END GENERATED CHAPTERS",
                 yml, flags=re.S)
    with open(yml_path, "w", encoding="utf-8") as f:
        f.write(yml)

    with open(os.path.join(ROOT, f"build-report-v{vol}.md"), "w", encoding="utf-8") as f:
        f.write(f"# Build report, volume {vol}\n\n")
        for r in report:
            f.write(f"- {r}\n")
    print(f"processed {len(files)} chapters; {len(report)} report items")
    if skipped:
        print("left alone (hand-edited): " + ", ".join(skipped))


if __name__ == "__main__":
    build(int(sys.argv[1]) if len(sys.argv) > 1 else 1)
