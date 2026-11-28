"""Mechanical checks on the chapter files of a volume.

Usage: python3 -I scripts/check.py 1

Reports, per chapter: status, page markers missing/duplicated/out of order,
footnote references without definitions (and vice versa), leftover OCR
blocks, CHECK comments, unbalanced $ math, and stray OCR debris.
"""

import collections
import glob
import importlib
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))


def main(vol):
    S = importlib.import_module(f"structure_v{vol}")
    expected = {}
    for bnum, btitle, bpage, chs in S.BOOKS:
        for i, c in enumerate(chs):
            expected[c[0]] = c[2]
    nums = sorted(expected)
    problems = 0
    all_pages = []
    checks = []
    for n in nums:
        path = os.path.join(ROOT, "text", f"vol{vol}", f"ch{n:02d}.qmd")
        if os.path.exists(path):
            s = open(path, encoding="utf-8").read()
        else:
            # a chapter temporarily split into halves (ch30a.qmd, ch30b.qmd)
            parts = sorted(glob.glob(os.path.join(ROOT, "text", f"vol{vol}", f"ch{n:02d}?.qmd")))
            s = "\n\n".join(open(x, encoding="utf-8").read() for x in parts)
        out = []
        status = re.search(r"^status:\s*(\S+)", s, re.M)
        status = status.group(1) if status else "?"
        body = re.sub(r"<!--.*?-->", "", s, flags=re.S)
        pages = [int(x) for x in re.findall(r"\{#v%dp(\d+) \.pagenum\}" % vol, body)]
        all_pages += pages
        dup = [p for p, k in collections.Counter(pages).items() if k > 1]
        if dup:
            out.append(f"duplicate page markers {dup}")
        if pages != sorted(pages):
            out.append("page markers out of order")
        refs = [m.group(1) for m in re.finditer(r"\[\^([^\]]+)\]", body)
                if not (m.start() == 0 or body[m.start() - 1] == "\n") or body[m.end():m.end() + 1] != ":"]
        defs = re.findall(r"^\[\^([^\]]+)\]:", body, re.M)
        cref = collections.Counter(refs)
        missing_def = sorted(set(refs) - set(defs))
        unused = sorted(set(defs) - set(refs))
        twice = sorted(k for k, v in cref.items() if v > 1)
        if missing_def:
            out.append(f"refs without definition {missing_def}")
        if unused:
            out.append(f"definitions never referenced {unused}")
        if twice:
            out.append(f"refs used twice {twice}")
        if "ocr-display" in body:
            out.append(f"{body.count('ocr-display')} OCR-display blocks left")
        if re.search(r"\{\^", body):
            out.append("raw {^ marker left")
        # $ balance per block (ignoring $$ blocks and code)
        nocode = re.sub(r"```.*?```", "", body, flags=re.S)
        nocode = re.sub(r"\$\$.*?\$\$", "", nocode, flags=re.S)
        for i, block in enumerate(nocode.split("\n\n")):
            if block.replace("\\$", "").count("$") % 2:
                out.append(f"odd number of $ in: {block.strip()[:70]!r}")
        for m in re.finditer(r"<!--\s*CHECK(.*?)-->", s, re.S):
            checks.append(f"ch{n:02d}: CHECK{m.group(1).strip()[:150]}")
        debris = re.findall(r"(?<![\w$])(?:66|99)(?![\w%])", body)
        nfn = len(defs)
        print(f"ch{n:02d} [{status}] pages {min(pages) if pages else '-'}–{max(pages) if pages else '-'}, "
              f"{len(pages)} markers, {nfn} footnotes" + ("" if not out else ""))
        for o in out:
            print("    ! " + o)
        problems += len(out)
    exp_pages = set(range(1, S.LAST_PAGE + 1))
    # pages without body text: book title pages and their blank versos
    for bnum, btitle, bpage, chs in S.BOOKS:
        exp_pages -= {bpage, bpage + 1}
    missing = sorted(exp_pages - set(all_pages))
    extra = sorted(set(all_pages) - exp_pages)
    print(f"\npage markers missing: {missing}")
    if extra:
        print(f"unexpected page markers: {extra}")
    print(f"\n{len(checks)} CHECK comments:")
    for c in checks:
        print("  " + c)
    print(f"\n{problems} problems")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 1)
