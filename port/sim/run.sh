#!/bin/bash
# Runs the simulated console with a list of inputs (see input.py) and leaves log.txt, pictures and saves in the run's folder.
#     sim/run.sh <build folder> <converted data> <input list> <ticks> <new folder for the run> [saves to start with]
# Settings: SIM_SHOT="300 600" saves pictures of these ticks, SIM_FAST=0 runs in real time; more at the top of sim.c and simbot.cpp.
# A picture shows what the game shows, so some scenes are explicit.
set -euo pipefail
port=$(cd "$(dirname "$0")/.." && pwd)
[ $# -ge 5 ] || { sed -n 2,5p "$0"; exit 1; }
b=$(cd "$1" && pwd); data=$(cd "$2" && pwd); in=$3; ticks=$4; [ ! -e "$5" ] || { echo "The folder $5 is there already."; exit 1; }
mkdir -p "$5"/{app0/tailor,ux0/data/ntraholic,ur0/data}; r=$(cd "$5" && pwd)
ln -s "$port/fonts" "$r/app0/fonts"; ln -s "$port"/tailor/* "$r/app0/tailor/"; ln -s "$port/vita/sce_sys/pic0.png" "$r/app0/tailor/boot.png"; mkdir "$r/app0/sce_sys"; ln -s "$port/vita/sce_sys/trophy" "$r/app0/sce_sys/trophy"
for f in "$data"/*; do ln -s "$f" "$r/ux0/data/ntraholic/"; done; touch "$r/ur0/data/libshacccg.suprx"; [ $# -lt 6 ] || cp -r "$6" "$r/ux0/data/ntraholic/save"
python3 "$port/sim/input.py" "$in" > "$r/in.txt"
SIM_FAST=${SIM_FAST-1} SIM_ROOT=$r SIM_INPUT=$r/in.txt SIM_TICKS=$ticks qemu-arm -cpu cortex-a9 "$b/sim/ntraholic" > "$r/log.txt" 2>&1 || echo "ended with exit code $?" | tee -a "$r/log.txt"
grep REFUSED "$r/log.txt" | sort | uniq -c || echo "The simulated console refused nothing."
tail -3 "$r/log.txt"
