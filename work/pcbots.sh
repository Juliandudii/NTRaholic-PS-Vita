#!/bin/bash
# pcbots.sh <frames> <save:seed>...: random clicking on the PC build after loading a save, four at a time
S=/tmp/claude-0/s/686048721286/scratchpad; fr=$1; shift; export fr S; cd /home/user/ntraholic-vita-port/port
one() { s=${1%%:*}; k=${1##*:}; f=$S/mk2/$s-$k; rm -rf $f.save; cp -r $S/sv_$s $f.save; printf "60 click 960 865\n160 click 1090 573\n500 bot speed ${SP:-12}\n501 bot monkey $k\n" > $f.txt; GAME_FAST=1 LP_NUM_THREADS=1 BOT_LOG=1 timeout ${T:-110} ${B:-$S/build/ntraholic} $S/vdata --shots $S/shots --save $f.save --scene 0 --frames $fr --script $f.txt > $f.log 2>&1; echo "exit code $?" >> $f.log; rm -rf $f.save; echo "$s:$k $(grep "clicks on" $f.log | cut -c1-90); scenes $(grep -c "^scene" $f.log); $(grep "frames in" $f.log | cut -c1-70); $(tail -1 $f.log)"; }
export -f one; printf "%s\n" "$@" | xargs -P4 -I{} bash -c 'one {}'
