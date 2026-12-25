#!/bin/bash
# cmp.sh <save> <frames> <script>: the same run on 32-bit x86 and on the emulated ARM CPU, then the first differences
S=/tmp/claude-0/s/686048721286/scratchpad; cd $S; f() { rm -rf mk/$1.save; cp -r $4 mk/$1.save; GAME_FAST=1 BOT_LOG=1 timeout 250 $2 $S/vdata --shots $S/shots --save mk/$1.save --scene 0 --frames $3 --script $5 2>&1 | grep -v "^scene .*objects\|test. mem\|frames in" > mk/$1.log; }
f cx$4 "$S/build32/ntraholic" $2 $S/$1 $3 & f ca$4 "qemu-arm -cpu cortex-a9 $S/buildarm/ntraholic" $2 $S/$1 $3 & wait; echo "$1: $(wc -l < mk/ca$4.log) lines, $(diff mk/cx$4.log mk/ca$4.log | grep -c '^[<>]') different"; diff mk/cx$4.log mk/ca$4.log | head -${5:-6} | cut -c1-200
