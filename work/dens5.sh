#!/bin/bash
# dens5.sh <scene> <story|replay> <name>: stored pixels per screen pixel of every picture of a story; no picture of the run is kept
S=/tmp/claude-0/s/686048721286/scratchpad; cd /home/user/ntraholic-vita-port/port || exit 1
d=$S/v2/dens5; n=$1$2_$3; sv=$d/save${SLOT:-0}; mkdir -p "$sv"; cp -r $S/sv_A/. "$sv/"; f=$d/$n.txt
( echo "20 load 2"; [ $1 != 2 ] && echo "300 scene $1"; printf "460 bot speed 6\n460 bot $2 $3\n" ) > "$f"
env -u PLAIN DENS=$d/$n.tsv CLOCK=1766430000 BOT_QUIT=1 GAME_FAST=1 timeout 150 $S/build/ntraholic $S/vdata --shots $S/shots --save "$sv" --scene 0 --frames 15000 --script "$f" > $d/$n.log 2>&1
true
