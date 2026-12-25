#!/bin/bash
# asanrun.sh <script file> [save folder]: one test script with the memory-checked program
S=/tmp/claude-0/s/686048721286/scratchpad; f=$(realpath $1); [ -s "$f" ] || { echo "no script $1"; exit 1; }; n=$(basename $(dirname $f))_$(basename $f .txt); o=$S/v2/61/asan; mkdir -p $o; rm -rf $o/sv_$n; cp -r ${2:-$S/sv_A} $o/sv_$n; fr=$(($(grep -oE '^[0-9]+' $f | sort -n | tail -1)+10))
cd /home/user/ntraholic-vita-port/port; ASAN_OPTIONS=detect_leaks=0:detect_stack_use_after_return=0 PLAIN=1 GAME_FAST=1 DRAW_EVERY=2 CLOCK=1766430000 GAME_SEED=5 timeout 240 $S/buildasan/ntraholic $S/vdata --shots $o --save $o/sv_$n --scene 0 --frames $fr --script $f > $o/$n.log 2>&1; e=$?
echo "$n: end $e, $(grep -c "ERROR: AddressSanitizer" $o/$n.log) memory errors, $(grep -c "xception\]" $o/$n.log) exceptions"
