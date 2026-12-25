#!/bin/bash
# nd.sh <run>: the same story again, to find what differs from run to run
S=/tmp/claude-0/s/686048721286/scratchpad; d=$S/v2/60/nd/r$1; rm -rf $d; mkdir -p $d; cp -r $S/sv_A $d/sv; cd /home/user/ntraholic-vita-port/port; env -u PLAIN GAME_FAST=1 CLOCK=1766430000 GAME_SEED=5 timeout 300 $S/build/ntraholic $S/vdata --shots $d --save $d/sv --scene 0 --frames 2610 --script $S/v2/60/nd/rw.txt > $d/log 2>&1
echo "$1 $(md5sum < $d/X.png | cut -c1-8) $(grep -c "\[draws\]" $d/log)"
