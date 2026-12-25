#!/bin/bash
# walktest.sh <program>: the walking self test in the five places where one walks
S=/tmp/claude-0/s/686048721286/scratchpad; cd /home/user/ntraholic-vita-port/port
for c in 2 1 7; do d=$(mktemp -d $S/v2/64/wt.XXXXXX); cp $S/sv_A/* $d/ 2>/dev/null; q="20 load 2\n"; [ $c != 2 ] && q="$q 460 scene $c\n"; printf "$q 760 walktest\n" > $d.txt; echo "scene $c"; NOGL=1 PLAIN=1 GAME_FAST=1 nice -n 5 $S/$1/ntraholic $S/vnew --save $d --scene 0 --frames 765 --script $d.txt 2>&1 | grep -a "^walk\|walk:" | cut -c1-330; done
