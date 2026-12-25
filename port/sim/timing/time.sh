#!/bin/bash
# Times the game on the model of the Vita's processor and counts the work of its graphics chip, for a stretch of pictures:
#     timing/time.sh <folder of timing/build.sh> <build folder of ../../build.sh> <converted data> <new folder> <from> <to> "<commands>" [saves to start with]
# Run ../build.sh first. Commands are those of simbot.cpp. Example, the title screen:   ... 100 160 ""        A saved game at home:   ... 500 560 "20 load 2" saves
# processor.tsv: a line for each picture and one for each function; pixels.txt: what was drawn. summary.py explains both. MODEL=",l1=4,walk=5" sets the faster memory of the published measurements.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); port=$(cd "$here/../.." && pwd)
[ $# -ge 7 ] || { sed -n 2,4p "$0"; exit 1; }
t=$(cd "$1" && pwd); b=$(cd "$2" && pwd); data=$(cd "$3" && pwd); from=$5 to=$6; [ ! -e "$4" ] || { echo "The folder $4 is there already."; exit 1; }
mkdir -p "$4"/{app0/tailor,ux0/data/ntraholic,ur0/data}; r=$(cd "$4" && pwd); PATH="${VITASDK:?Please set VITASDK to the folder of your VitaSDK}/bin:$PATH"
ln -s "$port/fonts" "$r/app0/fonts"; ln -s "$port"/tailor/* "$r/app0/tailor/"; ln -s "$port/vita/sce_sys/pic0.png" "$r/app0/tailor/boot.png"
for f in "$data"/*; do ln -s "$f" "$r/ux0/data/ntraholic/"; done; touch "$r/ur0/data/libshacccg.suprx"; [ $# -lt 8 ] || cp -r "$8" "$r/ux0/data/ntraholic/save"
python3 "$here/symbols.py" arm-vita-eabi-nm "$b/sim/ntraholic" "$r/symbols" "$b"/sim/{sim,simgxm,bot,simbot}.o; : > "$r/in.txt"
SIM_PIX=1 SIM_FAST=1 SIM_ROOT=$r SIM_INPUT=$r/in.txt SIM_TICKS=$((to + 20)) SIM_BOT="$7" QEMU_CPU=cortex-a9 "$t/qemu-arm" -plugin "$t/a9.so,sym=$r/symbols,out=$r/processor.tsv,from=$from,to=$to${MODEL:-}" "$b/sim/ntraholic" > "$r/log.txt" 2>&1 || echo "ended with exit code $?"
python3 "$here/summary.py" "$r/processor.tsv" "$r/pixels.txt" "$from" "$to" "${LINES_OF_FUNCTIONS:-0}"
