#!/bin/bash
# lates.sh <out folder> <script files...>: like late.sh, but with whole test scripts (places, phone pages, minigames); 4 at a time
S=/tmp/claude-0/s/686048721286/scratchpad; o=$1; shift; mkdir -p $o
one() { o=$1; f=$2; n=$(basename $(dirname $f))_$(basename $f .txt); sv=$o/$n.save; cp -r ${SV:-$S/sv_A} $sv; k=$(($(grep -oE '^[0-9]+' $f | tail -1)+10)); cd /home/user/ntraholic-vita-port/port; export ${ORD:+ORDER=$ORD/scr_$n.ord} LATES=1; LOADER=${LOADER:-100,7} SPARE=${SPARE:-95} PLAIN=1 GAME_FAST=1 DRAW_EVERY=1 CLOCK=1766430000 GAME_SEED=5 timeout ${T:-100} $S/build_nogl/ntraholic ${DATA:-$S/vdata} --shots $S/shots --save $sv --scene 0 --frames $k --script $f > $o/$n.log 2>&1; r=$?; [ $r = 0 ] || echo "$n: exit $r"; case $sv in $S/v2/61/*) rm -r $sv;; esac; }
export -f one; export S; printf "%s\n" "$@" | xargs -P4 -I{} bash -c "one $o {}"
