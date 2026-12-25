#!/bin/bash
# autoshot.sh <program> <name>: lets the automatic save happen at home and takes its picture out of the file
S=/tmp/claude-0/s/686048721286/scratchpad; cd /home/user/ntraholic-vita-port/port; d=$(mktemp -d $S/v2/64/as.XXXXXX); cp $S/sv_A/* $d/; printf '20 load 2\n' > $d.txt
PLAIN=1 GAME_FAST=1 DRAW_EVERY=1 LOADER=100000,100000 SPARE=95 nice -n 5 $S/$1/ntraholic $S/vnew --save $d --scene 0 --frames 900 --script $d.txt > $d.log 2>&1; echo "$1 exit $?"; ls -la $d | awk '{print $5,$9}' | tail -n +4 | tr '\n' ' '; echo $d > $S/v2/64/as_$2
