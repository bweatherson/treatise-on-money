"""Map printed page numbers to HathiTrust scan numbers (seq) for a volume.

Some scans repeat pages (the v.2 scan has most spreads twice). This script
drops scans whose OCR text is nearly identical to a recent earlier scan, reads
the folio from the running head of each remaining scan, and fills gaps by
counting. It writes source/vVOL-pagemap.json ({"page": seq}) and prints
anomalies.

Usage: python3 -I scripts/pagemap.py VOL FIRST_SEQ LAST_SEQ FIRST_PAGE
  FIRST_SEQ / FIRST_PAGE: a scan known to carry a given arabic page
  (e.g. 47 3 for v.2, where Chapter 22 opens on p. 3).
"""

import difflib
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def text(vol, seq):
    p = os.path.join(ROOT, "source", f"v{vol}", f"{seq:08d}.txt")
    return open(p, encoding="utf-8").read() if os.path.exists(p) else ""


def folios(t):
    L = [l.strip() for l in t.split("\n") if l.strip()]
    head = " ".join(L[:3])
    head = re.sub(r"\b(?:CH|BK|Ch|Bk|OH|CB|cH|ch|bk|BE|OB)\s*\.?\s*[\dIVXLlΙ|ıшПпi]{1,4}\.?", "", head)
    nums = [int(x) for x in re.findall(r"(?<![\d.,£$])(\d{1,3})(?![\d.,%])", head)]
    if L and re.fullmatch(r"\d{1,3}", L[-1]):
        nums.append(int(L[-1]))
    return nums


def main():
    vol, first_seq, last_seq, first_page = (int(x) for x in sys.argv[1:5])
    # 1. drop repeated scans
    unique = []
    dropped = []
    for seq in range(first_seq, last_seq + 1):
        t = text(vol, seq)
        dup = None
        if len(t.strip()) > 40:
            for prev in unique[-6:]:
                pt = text(vol, prev)
                if abs(len(pt) - len(t)) < 0.1 * len(t) and \
                        difflib.SequenceMatcher(None, pt, t, autojunk=False).quick_ratio() > 0.97 and \
                        difflib.SequenceMatcher(None, pt, t, autojunk=False).ratio() > 0.95:
                    dup = prev
                    break
        else:
            # near-empty scans: drop if an identical near-empty scan precedes (blank versos)
            pass
        if dup:
            dropped.append((seq, dup))
        else:
            unique.append(seq)
    # 2. number the unique scans: count up, re-anchoring on detected folios
    pagemap = {}
    page = first_page
    anomalies = []
    for seq in unique:
        f = folios(text(vol, seq))
        if page in f:
            pass
        elif any(abs(x - page) <= 3 for x in f) and len(text(vol, seq).strip()) > 200:
            new = next(x for x in f if abs(x - page) <= 3)
            anomalies.append(f"seq {seq}: expected p. {page}, running head says {new}; using {new}")
            page = new
        pagemap[page] = seq
        page += 1
    out = os.path.join(ROOT, "source", f"v{vol}-pagemap.json")
    with open(out, "w") as fh:
        json.dump({str(k): v for k, v in sorted(pagemap.items())}, fh, indent=0)
    print(f"{len(dropped)} repeated scans dropped; {len(pagemap)} pages mapped "
          f"(pp. {min(pagemap)}–{max(pagemap)}); written to {os.path.relpath(out, ROOT)}")
    for a in anomalies:
        print("  " + a)
    # sanity: pages whose running head disagrees with the assigned number
    bad = []
    for p, seq in sorted(pagemap.items()):
        f = folios(text(vol, seq))
        if f and p not in f and len(text(vol, seq).strip()) > 200:
            bad.append(f"p{p}=seq{seq} head{f}")
    if bad:
        print(f"  {len(bad)} pages where the running head doesn't show the assigned number "
              f"(often just a chapter number on odd pages): " + "; ".join(bad[:40]))


if __name__ == "__main__":
    main()
