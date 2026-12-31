#!/usr/bin/env bash
# Run Veron's native Vulkan test from a separate VWF-capable checkout.
set -euo pipefail
cd "$(dirname "$0")/.."
: "${VERON_ROOT:?Set VERON_ROOT to a VWF-capable checkout}"
root=$PWD
mkdir -p views checks
tmp=$(mktemp -d)
export VERON_ONLY=StationSquare VERON_WORLDS="$root" VERON_SCENE_DIR="$tmp"
export VERON_LOOK="$(PYTHONPATH=tools python - <<'PY'
import numpy as np
def xyz(p): return np.round((np.array(p)-[0,-2.5,1300])*.09,5)
cameras=[
 [160,17,1640,-26,12],[200,13.23,1495,90,10],[-459,13.23,1169,90,11],
 [-340,13.25,1987,0,13],[258,16,803,0,10],[-284,17,1683,-90,10],
 [-13,84,1297,-26,18],[516,67,1771,90,0],[915,-202,927,180,3],
 [-458,18,1897,117,4],[263,16,926,180,6],[-425,16,1112,-42,15],
 [237,17,1630,-82,10],[378,18,817,83,8],
 [-461,16,1057,-48,16],[-349,16,1654,150,9],[228,18,1669,69,13],
 [915,67,1770,0,-20],[915,-202,584,90,9],[200,16,1235,0,10],
 [-447,18,1951,110,6],[-293,16,1702,0,12],[-41,84,1280,-26,26],
 [105,18,1557,-24,18],[747,67,1771,-92,6],[397,67,1648,180,5],[629,17,823,-94,8],[-340,17,1864,179,5]]
print(';'.join(' '.join(map(str,[*xyz(p[:3]),*np.radians(p[3:])])) for p in cameras))
PY
)"
cd "$VERON_ROOT"
cargo test file_views -- --ignored --nocapture 2>&1 | tee "$root/checks/file_views.log"
mv "$tmp"/StationSquare-*.png "$root/views"
rmdir "$tmp"
cd "$root"
python tools/sheets.py
