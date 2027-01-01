#!/bin/sh
# Builds a world from its source to its .vwf, as README.md tells:
#
#     ./build.sh <World> [Veron's source] [share of all rays]
#
# Lighting it takes some minutes. With 0.1 for the share it is a rough draft of that,
# and with 0 it keeps the light it was given the last time here.
set -e
cd "$(dirname "$0")"
world=$1 veron=$(realpath "${2:-../../veron}") share=${3:-1}
file=$PWD/build/$world.json baked=$veron/rooms/$world
mkdir -p build "$baked"

case $world in
    # These are written by hand.
    Marquee | Penthouse) cp "$world.json" build/ ;;
    Stillwater | WavePool | SteveJobsTheater) "./$world.py" ;;
    *) sed -n '2,7s/^# \?//p' build.sh && exit 1 ;;
esac
case $world in
    WavePool | SteveJobsTheater) ./prints.py "$world" "$baked" ;;
esac
case $world in
    Stillwater) cp sounds/lake.ogg sounds/cabin.ogg "$baked" ;;
    WavePool) cp sounds/pool.ogg "$baked" ;;
    SteveJobsTheater) cp sounds/hall.ogg sounds/theater.ogg "$baked" ;;
esac

VERON_WORLD=$file "$veron/scripts/rooms.sh" "$world" "$share"
"$veron/sdk/vwf.py" "$file" "$baked" "../images/$world.png" "../$world.vwf"
"$veron/sdk/library.py" ..
