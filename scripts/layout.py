"""Rebuild text lines from the word boxes in HathiTrust's PDF text layer.

pdftotext -bbox gives every OCR word with a tight glyph bounding box, but the
PDF's own line grouping is unreliable. This module groups words into lines by
vertical position and records, for each line, its left edge (indentation) and
font size (to tell footnotes from body text). It also distinguishes em-dashes
from hyphens by glyph width, and spots raised small footnote markers.

Usage (debugging):  python3 -I scripts/layout.py source/bbox/v1.html PDFPAGE
"""

import html
import re
import statistics
import sys
from dataclasses import dataclass, field

PAGE_RE = re.compile(r'<page width="([\d.]+)" height="([\d.]+)">(.*?)</page>', re.S)
WORD_RE = re.compile(
    r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>'
)

# Letters that reach the x-height only (no ascender/descender); used to
# estimate font size from words that have ascenders.
ASCENDERS = set("bdfhklt" + "ABCDEFGHIJKLMNOPQRSTUVWXYZ" + "0123456789")
DESCENDERS = set("gjpqy")


@dataclass
class Word:
    x0: float
    y0: float
    x1: float
    y1: float
    text: str

    @property
    def h(self):
        return self.y1 - self.y0

    @property
    def w(self):
        return self.x1 - self.x0

    @property
    def cy(self):
        return (self.y0 + self.y1) / 2


@dataclass
class Line:
    words: list = field(default_factory=list)
    baseline: float = 0.0
    size: float = 0.0  # approximate cap/ascender height
    x0: float = 0.0
    x1: float = 0.0
    text: str = ""

    def __repr__(self):
        return f"Line(x0={self.x0:.0f}, base={self.baseline:.0f}, size={self.size:.1f}, {self.text!r})"


def read_pages(path):
    """Return a list of (width, height, [Word]) per PDF page (index 0 = PDF page 1)."""
    s = open(path, encoding="utf-8").read()
    pages = []
    for m in PAGE_RE.finditer(s):
        words = [
            Word(float(a), float(b), float(c), float(d), html.unescape(t))
            for a, b, c, d, t in WORD_RE.findall(m.group(3))
        ]
        pages.append((float(m.group(1)), float(m.group(2)), words))
    return pages


def _is_big(w):
    """A word whose box spans ascender height (useful for baselines)."""
    t = w.text
    return len(t) >= 2 and any(c in ASCENDERS for c in t) and not any(c in DESCENDERS for c in t)


def group_lines(words, tol=None):
    """Group words into lines. Returns [Line] sorted top to bottom."""
    if not words:
        return []
    anchors = [w for w in words if _is_big(w) and w.h >= 5]
    if not anchors:
        anchors = [w for w in words if w.h >= 4] or list(words)
    # Cluster anchor baselines (y1).
    anchors.sort(key=lambda w: w.y1)
    clusters = []
    for w in anchors:
        if clusters and abs(w.y1 - statistics.median(x.y1 for x in clusters[-1])) <= (tol or 3.0):
            clusters[-1].append(w)
        else:
            clusters.append([w])
    lines = []
    for c in clusters:
        base = statistics.median(w.y1 for w in c)
        size = statistics.median(w.h for w in c)
        lines.append(Line(words=[], baseline=base, size=size))
    # Assign every word to the line whose band contains it best.
    for w in words:
        best, bestd = None, None
        for ln in lines:
            top = ln.baseline - ln.size * 1.15
            bot = ln.baseline + ln.size * 0.45
            if w.y1 < top - 1 or w.y0 > bot + 1:
                d = min(abs(w.y1 - ln.baseline), abs(w.y0 - top)) + 50
            else:
                d = abs(w.cy - (ln.baseline - ln.size / 2))
            if bestd is None or d < bestd:
                best, bestd = ln, d
        best.words.append(w)
    lines = [ln for ln in lines if ln.words]
    for ln in lines:
        ln.words.sort(key=lambda w: w.x0)
        ln.x0 = min(w.x0 for w in ln.words)
        ln.x1 = max(w.x1 for w in ln.words)
    # Merge lines that overlap heavily (e.g. a line split by a tall bracket).
    lines.sort(key=lambda l: l.baseline)
    return lines


def dash_kind(w, size):
    """Classify a lone dash-like token by width relative to font size."""
    if w.w >= 0.75 * size:
        return "—"  # em-dash
    return "-"


SUPERSCRIPTS = {"1": "¹", "2": "²", "3": "³", "4": "⁴", "5": "⁵", "6": "⁶", "7": "⁷", "8": "⁸", "9": "⁹", "*": "*", "†": "†"}


def line_text(ln):
    """Join a line's words with spacing inferred from the gaps between boxes.

    Footnote markers (small raised digits) are written as {^N}.
    Lone dashes are classified as hyphen or em-dash by width.
    """
    out = []
    prev = None
    size = ln.size or 10
    for w in ln.words:
        t = w.text
        raised = w.y1 < ln.baseline - 0.30 * size and w.h < 0.75 * size
        if raised and re.fullmatch(r"[1-9*†]|[¹²³⁴⁵⁶⁷⁸⁹]", t):
            t = "{^" + {"¹": "1", "²": "2", "³": "3", "⁴": "4", "⁵": "5", "⁶": "6", "⁷": "7", "⁸": "8", "⁹": "9"}.get(t, t) + "}"
            out.append(t)
            prev = w
            continue
        if t in ("-", "—", "–", "_"):
            t = dash_kind(w, size)
        if prev is None:
            out.append(t)
        else:
            gap = w.x0 - prev.x1
            tight = gap < 0.18 * size
            if t in (",", ".", ";", ":", ")", "?", "!", "'s") or re.match(r"^[,.;:)?!]", t):
                out.append(t if gap < 0.45 * size else " " + t)
            elif out and out[-1].endswith(("-", "—", "(")) and gap < 0.45 * size:
                out.append(t)
            elif t in ("-", "—") and gap < 0.45 * size:
                out.append(t)
            elif tight:
                out.append(t)
            else:
                out.append(" " + t)
        prev = w
    return "".join(out)


def page_lines(words):
    lines = group_lines(words)
    for ln in lines:
        ln.text = line_text(ln)
    return lines


if __name__ == "__main__":
    pages = read_pages(sys.argv[1])
    for p in sys.argv[2:]:
        W, H, words = pages[int(p) - 1]
        print(f"=== PDF page {p}  ({W:.0f}x{H:.0f}, {len(words)} words)")
        for ln in page_lines(words):
            print(f"{ln.x0:6.1f} {ln.baseline:6.1f} {ln.size:5.1f} | {ln.text}")
