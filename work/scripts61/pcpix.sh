#!/bin/bash
# pcpix.sh <name> <from> <to> <save folder> "<commands; ...>": counts the graphics chip's work with the PC build that draws nothing
S=/tmp/claude-0/s/686048721286/scratchpad; d=${OUTP:-$S/v2/62/pcpix}; mkdir -p $d; n=$1; rm -rf $d/$n.save; mkdir $d/$n.save; [ "$4" = - ] || cp -r $4/. $d/$n.save/; echo "$5" | tr ';' '\n' | sed -E 's/^ *//; s/^([0-9]+) (speed|story|replay|chat) /\1 bot \2 /' | grep . > $d/$n.txt; cd /home/user/ntraholic-vita-port/port
PIXELS=$d/$n.px PLAIN=1 AREA=111 CLOCK=1766430000 BOT_QUIT=1 GAME_SEED=${SEED:-5} GAME_FAST=1 DRAW_EVERY=1 timeout ${T:-200} $S/${BP:-buildpix}/ntraholic ${DATA:-$S/vdata} --shots $S/shots --save $d/$n.save --scene 0 --frames $3 --script $d/$n.txt > $d/$n.log 2>&1; echo "$n exit $? lines $(wc -l < $d/$n.px)"; rm -rf $d/$n.save
