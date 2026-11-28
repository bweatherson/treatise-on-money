#!/bin/zsh
# Extract the scan of printed page(s) as a downscaled PNG for proofreading.
# Usage: scripts/pageimg.sh VOL PAGE [PAGE ...]     (arabic page numbers)
# Writes source/pages/vVOL/pNNN.png
set -e
vol=$1; shift
pdf=$(ls source/pdf/v${vol}-*.pdf)
mkdir -p source/pages/v${vol}
tmp=$(mktemp -d)
for page in "$@"; do
  seq=$(python3 -I -c "
import sys; sys.path.insert(0,'scripts'); import structure_v${vol} as s
pm=getattr(s,'PAGE_MAP',None)
print(pm[$page] if pm else $page + s.SEQ_OFFSET)")
  pdfpage=$((seq + 1))
  pdfimages -f $pdfpage -l $pdfpage -png "$pdf" "$tmp/x"
  big=$(ls -S "$tmp"/x-*.png | head -1)
  out=$(printf "source/pages/v%s/p%03d.png" $vol $page)
  sips -Z 1700 "$big" --out "$out" >/dev/null
  rm -f "$tmp"/x-*.png
  echo "$out"
done
rmdir "$tmp"
