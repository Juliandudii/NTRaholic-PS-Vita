#!/bin/bash
# pt.sh <dir> <frames> <script names...>: runs test scripts in parallel, each with its own copy of the save
S=/tmp/claude-0/s/686048721286/scratchpad; d=$(realpath $1); shift
one() { rm -rf $d/sv_$1; cp -r ${SV:-$S/sv_A} $d/sv_$1; n=$(($(grep -oE '^[0-9]+' $d/$1.txt | tail -1)+10)); (cd $S; PLAIN=${PLAIN:-1} GAME_FAST=1 T=100 N=${NL:-200} CLOCK=${CLOCK:-1766430000} bash run.sh --shots $d --save $d/sv_$1 --scene 0 --frames $n --script $d/$1.txt > $d/$1.log 2>&1); echo "== $1 ($n)"; grep "xception\|rror\] [^0-9]\|ABORT\|egmentation\|unknown\|no such" $d/$1.log | grep -v "DOTWEEN\|start msg\|not continueable\|before click\|after click" | cut -c1-220 | tail -${L:-8}; }
for i in "$@"; do one $i & done; wait
