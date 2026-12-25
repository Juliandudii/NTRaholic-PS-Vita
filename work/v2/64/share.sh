#!/bin/bash
S=/tmp/claude-0/s/686048721286/scratchpad; cd /home/user/ntraholic-vita-port/port
for c in 1 2 3 7; do d=$(mktemp -d $S/v2/64/sh.XXXXXX); cp $S/sv_A/* $d/; q="20 load 2\n"; [ $c != 2 ] && q="$q 460 scene $c\n"; t=700; for a in "r 0.9 0" "r 0 0.9" "r -0.9 0" "r 0 -0.9" "r 0.7 0.7" "r -0.7 -0.7" "r 0.7 -0.7" "r -0.7 0.7"; do q="$q$t stick $a\n"; t=$((t+220)); done; printf "$q" > $d.txt; echo "scene $c: $(NOGL=1 PLAIN=1 GAME_FAST=1 nice -n 5 $S/build/ntraholic $S/vnew --save $d --scene 0 --frames $t --script $d.txt 2>&1 | grep -a "\[share\]" | tail -1)"; done
