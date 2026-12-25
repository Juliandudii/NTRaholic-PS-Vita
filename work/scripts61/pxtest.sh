#!/bin/bash
# pxtest.sh <script file>: counts the graphics chip's work in one test script
S=/tmp/claude-0/s/686048721286/scratchpad; f=$(realpath $1); [ -s "$f" ] || { echo "no script $1"; exit 1; }; n=t_$(basename $(dirname $f))_$(basename $f .txt); d=$OUTP; mkdir -p $d; rm -rf $d/$n.save; cp -r ${2:-$S/sv_A} $d/$n.save; fr=$(($(grep -oE '^[0-9]+' $f | sort -n | tail -1)+10)); cd /home/user/ntraholic-vita-port/port
PIXELS=$d/$n.px PLAIN=1 AREA=111 GAME_FAST=1 DRAW_EVERY=1 CLOCK=1766430000 GAME_SEED=5 timeout 240 $S/${BP:-buildcut}/ntraholic ${DATA:-$S/vnew} --shots $d --save $d/$n.save --scene 0 --frames $fr --script $f > $d/$n.log 2>&1; echo "$n exit $? lines $(wc -l < $d/$n.px)"; rm -rf $d/$n.save
