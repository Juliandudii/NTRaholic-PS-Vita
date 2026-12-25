#!/bin/bash
# asanstory.sh "<scene> <kind> <name>": one story with the memory-checked program
S=/tmp/claude-0/s/686048721286/scratchpad; set -- $1; o=$S/v2/63/asanst; mkdir -p $o; n=$2_$3_$1; sv=A; [ $2 = replay ] && sv=B; rm -rf $o/sv_$n; cp -r $S/sv_$sv $o/sv_$n; ( echo "20 load 2"; [ $1 != 2 ] && echo "300 scene $1"; printf "460 bot speed 6\n460 bot $2 $3\n" ) > $o/$n.txt
cd /home/user/ntraholic-vita-port/port; ASAN_OPTIONS=detect_leaks=0:detect_stack_use_after_return=0 PLAIN=1 BOT_QUIT=1 GAME_FAST=1 DRAW_EVERY=3 CLOCK=1766430000 GAME_SEED=5 timeout 200 $S/buildasan/ntraholic $S/vdata --shots $o --save $o/sv_$n --scene 0 --frames 6000 --script $o/$n.txt > $o/$n.log 2>&1; e=$?; rm -rf $o/sv_$n
echo "$n: end $e, $(grep -c "ERROR: AddressSanitizer" $o/$n.log) memory errors; $(grep -a "\[bot\] story" $o/$n.log | cut -c1-90)"
