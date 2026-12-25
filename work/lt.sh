#!/bin/bash
# lt.sh <key folder> <script files...>: runs test scripts and records which letters the menus needed (one key file per run); env as in pt.sh
S=/tmp/claude-0/s/686048721286/scratchpad; k=$1; shift; mkdir -p $k; export k
one() { f=$1; n=$(basename $(dirname $f))_$(basename $f .txt)$X; w=$(mktemp -d $S/v2/60/ltshots/XXXX); cp -r ${SV:-$S/sv_A} $w/sv; fr=$(($(grep -oE '^[0-9]+' $f | sort -n | tail -1)+${MORE:-60})); rm -f $k/$n; cd /home/user/ntraholic-vita-port/port; PLAIN=1 GAME_FAST=1 DRAW_EVERY=${DRAW_EVERY:-4} LETTERS=$k/$n NOLETTERS=1 CLOCK=1766430000 GAME_SEED=5 timeout ${T:-60} $S/build/ntraholic $S/vdata --shots $w --save $w/sv --scene 0 --frames $fr --script $f > $k/$n.log 2>&1; r=$?; [ $r != 0 ] && echo "$n: exit $r"; rm -rf $w; }
export -f one; export S; printf '%s\n' "$@" | xargs -P4 -I{} bash -c 'one {}'
