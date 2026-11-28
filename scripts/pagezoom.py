"""Crop a horizontal band of a page scan at high resolution, for reading
footnotes, tables and equations that are hard to make out in the full-page image.

Usage (from the project root):
    python3 -I scripts/pagezoom.py VOL PAGE TOP BOTTOM
        PAGE    printed (arabic) page number, or sNN for a raw scan number (seq)
        TOP, BOTTOM   fractions of the page height, e.g. 0.7 1.0 for the foot

Writes source/pages/vVOL/zoom/pNNN-TOP-BOTTOM.png (about 1600 px wide) and
prints its path.
"""

import glob
import importlib
import os
import subprocess
import sys
import tempfile

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))


def main():
    vol, page, top, bottom = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
    S = importlib.import_module(f"structure_v{vol}")
    if page.startswith("s"):
        seq = int(page[1:])
        name = f"s{seq:03d}"
    else:
        seq = S.PAGE_MAP[int(page)] if getattr(S, "PAGE_MAP", None) else int(page) + S.SEQ_OFFSET
        name = f"p{int(page):03d}"
    pdf = glob.glob(os.path.join(ROOT, "source", "pdf", f"v{vol}-*.pdf"))[0]
    pdfpage = seq + 1
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["pdfimages", "-f", str(pdfpage), "-l", str(pdfpage), "-png", pdf,
                        os.path.join(tmp, "x")], check=True)
        files = sorted(glob.glob(os.path.join(tmp, "x-*.png")), key=os.path.getsize, reverse=True)
        im = Image.open(files[0])
        W, H = im.size
        band = im.crop((0, int(H * top), W, int(H * bottom)))
        # trim white side margins a little
        band = band.convert("L")
        scale = 1600 / band.size[0]
        band = band.resize((1600, max(1, int(band.size[1] * scale))), Image.LANCZOS)
        outdir = os.path.join(ROOT, "source", "pages", f"v{vol}", "zoom")
        os.makedirs(outdir, exist_ok=True)
        out = os.path.join(outdir, f"{name}-{top:.2f}-{bottom:.2f}.png")
        band.save(out)
        print(os.path.relpath(out, ROOT))


if __name__ == "__main__":
    main()
