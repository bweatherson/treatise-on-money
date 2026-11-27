"""Print the text of printed page N (from its marker to the next) plus its footnotes.
Usage: python3 -I scripts/pagetext.py VOL PAGE"""
import glob, re, sys
vol, page = sys.argv[1], int(sys.argv[2])
for f in sorted(glob.glob(f"text/vol{vol}/ch*.qmd")):
    s = open(f, encoding="utf-8").read()
    m = re.search(r"\[%d\]\{#v%sp%d \.pagenum\}" % (page, vol, page), s)
    if not m:
        continue
    n = re.search(r"\[\d+\]\{#v%sp\d+ \.pagenum\}" % vol, s[m.end():])
    body = s[m.start(): m.end() + n.start()] if n else s[m.start():].split("\n[^")[0]
    print(f"== {f}\n{body.strip()}\n")
    for d in re.findall(r"^\[\^v%sp%dn\d+\]:.*?(?=\n\n\[\^|\Z)" % (vol, page), s, re.M | re.S):
        print(d.strip()[:1500], "\n")
