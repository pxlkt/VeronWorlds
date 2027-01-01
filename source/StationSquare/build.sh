#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=${OMP_NUM_THREADS:-9}
mkdir -p checks baked
g++ -shared -O3 -march=native -fopenmp -fPIC tools/trace.cpp -lembree4 -o trace.so
python tools/bay.py | tee checks/model.log
python tools/plan.py
python tools/routes.py | tee checks/paths.log
python tools/audit.py | tee checks/sightlines.log
python tools/clearance.py | tee checks/clearance.log
python tools/lighting.py | tee checks/light.log
python tools/materials.py
python tools/mesh.py | tee checks/mesh.log
python tools/surround.py
# ../ambience.py makes them.
cp art/{boulevard,arcade,seaside}.ogg baked/
# The picture in the list is the one it has, unless render.sh made another.
[[ -e thumbnail.png ]] || cp ../../images/StationSquare.png thumbnail.png
python tools/vwf.py world.json baked thumbnail.png StationSquare.vwf
python tools/verify.py | tee checks/verified.log
if [[ -n "${VERON_ROOT:-}" ]]; then
  bun tools/browser.ts | tee checks/browser.log
fi
