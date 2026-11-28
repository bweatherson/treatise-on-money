"""Regenerate the page-reference links in text/vol2/keynes-index.qmd.

Edit the Index as plain text: fix entries, levels and page numbers, and don't
worry about the links. Then run

    python3 -I scripts/relink_index.py

It strips every existing reference link ("[172](../vol1/ch12.qmd#v1p172)" →
"172") and rebuilds them from the "i. …" / "ii. …" references, so corrected
numbers always point to the right page. Page markers ([409]{#v2p409 .pagenum})
and everything else are left untouched.
"""

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.path.dirname(HERE)

from build_index import link_refs  # noqa: E402


def main():
    path = os.path.join(ROOT, "text", "vol2", "keynes-index.qmd")
    s = open(path, encoding="utf-8").read()
    # remove existing reference links (not page-marker spans)
    s2 = re.sub(r"\[([^\]]+)\]\((?:\.\./vol1/)?ch\d\d\.qmd#v\dp\d+\)", r"\1", s)
    out = []
    in_body = False
    for line in s2.split("\n"):
        if line.startswith("::: {.book-index}"):
            in_body = True
        elif line.startswith(":::"):
            in_body = False
        if in_body and re.match(r"\s*- ", line):
            # protect a leading page marker
            m = re.match(r"(\s*- (?:\[\d+\]\{#v2p\d+ \.pagenum\} )?)(.*)$", line)
            line = m.group(1) + link_refs(m.group(2))
        out.append(line)
    s3 = "\n".join(out)
    open(path, "w", encoding="utf-8").write(s3)
    n = len(re.findall(r"\]\((?:\.\./vol1/)?ch\d\d\.qmd#v\dp\d+\)", s3))
    print(f"relinked: {n} page references")


if __name__ == "__main__":
    main()
