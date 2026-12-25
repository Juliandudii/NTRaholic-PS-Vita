#!/bin/bash
# one.sh <program> "<scene> <story|replay|chat> <name>" : a story with frequent collections and locked memory (env GC_EVERY, GC_ALLOC)
S=/tmp/claude-0/s/686048721286/scratchpad; B=$1; set -- $2; o=${O:-$S/v2/71/strict/st}; mkdir -p $o; n=$2_$3_$1; grep -q "^$n:" $o/sum.txt 2>/dev/null && exit 0; sv=A; [ $2 = replay ] && sv=B; d=$(mktemp -d $o/r.XXXXXX); cp -r $S/sv_$sv $d/sv; ( echo "20 load 2"; [ $1 != 2 ] && echo "300 scene $1"; printf "460 bot speed 6\n460 bot $2 $3\n" ) > $d/s.txt
cd /home/user/ntraholic-vita-port/port; ASAN_OPTIONS=detect_leaks=0:detect_stack_use_after_return=0 PLAIN=1 BOT_QUIT=1 GAME_FAST=1 DRAW_EVERY=3 CLOCK=1766430000 GAME_SEED=5 timeout ${T:-900} $B $S/vdata --shots $d --save $d/sv --scene 0 --frames 12000 --script $d/s.txt > $o/$n.log 2>&1; e=$?
echo "$n: end $e, $(grep -c "ERROR: AddressSanitizer" $o/$n.log) memory errors, finished $(grep -ac "finished after" $o/$n.log)" >> $o/sum.txt
