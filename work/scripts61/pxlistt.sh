#!/bin/bash
# pxlistt.sh <test name in all_rest, without t_> <tick> <out>: every drawing of one picture of a test script
S=/tmp/claude-0/s/686048721286/scratchpad; f=$(grep -E "/${1/_//}\.txt$" $S/v2/61/t3.lst | head -1); [ -z "$f" ] && for g in $(cat $S/v2/61/t3.lst); do [ "$(basename $(dirname $g))_$(basename $g .txt)" = "$1" ] && f=$g; done; d=$(mktemp -d $S/v2/62/pl.XXXX); cp -r $S/sv_A $d/sv; cd /home/user/ntraholic-vita-port/port
PIXELS=$d/x.px PIXLIST=$2 PLAIN=1 AREA=111 GAME_FAST=1 DRAW_EVERY=1 CLOCK=1766430000 GAME_SEED=5 timeout 240 $S/${BP:-buildcut}/ntraholic $S/vnew --shots $d --save $d/sv --scene 0 --frames $(($2+3)) --script $f > $d/log 2>&1; grep "^\[px\]" $d/log > $3; echo "$f: $(wc -l < $3) drawings"; rm -rf "$d"
