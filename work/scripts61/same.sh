#!/bin/bash
# same.sh "<commands>" <frames> [save]: how many of a picture's drawings are the same as in the picture before
S=/tmp/claude-0/s/686048721286/scratchpad; d=$(mktemp -d $S/v2/62/sa.XXXX); cp -r ${3:-$S/sv_A} $d/sv; echo "$1" | tr ';' '\n' | sed 's/^ *//' > $d/x.txt; cd /home/user/ntraholic-vita-port/port; SAMECMD=1 PLAIN=1 GAME_FAST=1 DRAW_EVERY=1 CLOCK=1766430000 GAME_SEED=5 timeout 100 $S/buildcut/ntraholic $S/vnew --shots $d --save $d/sv --scene 0 --frames $2 --script $d/x.txt 2>&1 | grep "^\[same\]" ; rm -rf "$d"
