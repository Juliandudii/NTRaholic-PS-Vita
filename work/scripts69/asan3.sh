#!/bin/bash
# asan3.sh <script file> [save folder]: one test script with the memory-checked program; the result as one line in v2/69/asan/sum.txt (skips finished ones)
S=/tmp/claude-0/s/686048721286/scratchpad; f=$(realpath $1); O=${OUTA:-$S/v2/69/asan}; n=$(basename $(dirname $f))_$(basename $f .txt); grep -q "^$n:" $O/sum.txt 2>/dev/null && exit 0; o=$(mktemp -d $O/r.XXXXXX); cp -r ${2:-$S/sv_A} $o/sv; fr=$(($(grep -oE '^[0-9]+' $f | sort -n | tail -1)+10))
cd /home/user/ntraholic-vita-port/port; ASAN_OPTIONS=detect_leaks=0:detect_stack_use_after_return=0 PLAIN=1 GAME_FAST=1 DRAW_EVERY=2 CAT=1 CLOCK=1766430000 GAME_SEED=5 timeout ${T:-400} $S/buildasan/ntraholic $S/vdata --shots $o --save $o/sv --scene 0 --frames $fr --script $f > $O/$n.log 2>&1; e=$?
echo "$n: end $e, $(grep -c "ERROR: AddressSanitizer" $O/$n.log) memory errors, $(grep -c "xception\]" $O/$n.log) exceptions" >> $O/sum.txt
