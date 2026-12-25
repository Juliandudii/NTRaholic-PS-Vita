#!/bin/bash
# st1.sh <build> <name> <frames> "<script>" [save]: one run with every picture drawn; prints the folder's saves
S=/tmp/claude-0/s/686048721286/scratchpad; cd /home/user/ntraholic-vita-port/port; d=$(mktemp -d $S/v2/64/st_$2.XXXXXX); mkdir $d/sv; cp -r ${5:-$S/sv_A}/* $d/sv/; printf "$4" > $d/t.txt
GAME_FAST=1 DRAW_EVERY=1 CLOCK=1766430000 GAME_SEED=5 LOADER=100000,100000 SPARE=95 timeout 300 nice -n 4 $S/$1/ntraholic $S/vnew --shots $d --save $d/sv --scene 0 --frames $3 --script $d/t.txt > $d/log 2>&1; r=$?; [ $r = 0 ] || echo "$2 $1: exit $r"; echo $d > $S/v2/64/st_$2.$1
