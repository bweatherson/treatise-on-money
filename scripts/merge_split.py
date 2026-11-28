"""Merge a chapter that was split for parallel proofreading back into one file.

Usage: python3 -I scripts/merge_split.py 2 30
  reads text/vol2/ch30a.qmd and ch30b.qmd, writes text/vol2/ch30.qmd, and
  moves the halves to source/firstpass/split-halves/.

Body text of A, then body of B, then A's footnote definitions, then B's.
The merged status is 'proofread' only if both halves are.
"""

import os
import re
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def parts(path):
    s = open(path, encoding="utf-8").read()
    m = re.match(r"(---\n.*?\n---\n)(.*)$", s, re.S)
    front, rest = m.group(1), m.group(2)
    rest = re.sub(r"^<!-- TEMPORARY HALF.*?-->\n", "", rest, flags=re.M)
    lines = rest.split("\n")
    k = next((i for i, l in enumerate(lines) if re.match(r"^\[\^v\dp\d+n\d+\]:", l)), len(lines))
    body = "\n".join(lines[:k]).strip("\n")
    defs = "\n".join(lines[k:]).strip("\n")
    status = re.search(r"^status:\s*(\S+)", front, re.M).group(1)
    return front, body, defs, status


def main():
    vol, n = sys.argv[1], int(sys.argv[2])
    d = os.path.join(ROOT, "text", f"vol{vol}")
    a, b = os.path.join(d, f"ch{n:02d}a.qmd"), os.path.join(d, f"ch{n:02d}b.qmd")
    fa, ba, da, sa = parts(a)
    fb, bb, db, sb = parts(b)
    status = "proofread" if sa == sb == "proofread" else "in-progress"
    front = re.sub(r"^status:\s*\S+", f"status: {status}", fa, count=1, flags=re.M)
    out = front + "\n" + ba + "\n\n" + bb + "\n\n" + "\n\n".join(x for x in (da, db) if x) + "\n"
    target = os.path.join(d, f"ch{n:02d}.qmd")
    if os.path.exists(target):
        sys.exit(f"{target} already exists; not overwriting")
    open(target, "w", encoding="utf-8").write(out)
    keep = os.path.join(ROOT, "source", "firstpass", "split-halves")
    os.makedirs(keep, exist_ok=True)
    shutil.move(a, keep)
    shutil.move(b, keep)
    print(f"merged into {os.path.relpath(target, ROOT)} (status: {status}); halves kept in "
          f"{os.path.relpath(keep, ROOT)}")


if __name__ == "__main__":
    main()
