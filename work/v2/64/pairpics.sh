#!/bin/bash
# pairpics.sh <name> <every> <frames> "<script>" [save]: the same script with the program from before and the new one, comparing the pictures by numbers
S=/tmp/claude-0/s/686048721286/scratchpad; d=$(mktemp -d $S/v2/64/pp_$1.XXXXXX)
for w in build_still build; do (mkdir -p $d/$w; cp -r ${5:-$S/sv_A} $d/$w/sv; printf "$4" > $d/$w.txt; cd /home/user/ntraholic-vita-port/port; GAME_FAST=1 CLOCK=1766430000 GAME_SEED=5 LOADER=100000,100000 SPARE=95 timeout 200 nice -n 5 $S/$w/ntraholic $S/vnew --shots $d/$w --save $d/$w/sv --scene ${SC:-0} --frames $3 --script $d/$w.txt > $d/$w.log 2>&1; echo "$w exit $?" >> $d/ex) & done; wait; cat $d/ex | grep -v "exit 0"; python3 -I $S/scripts61/shotdiff.py $d/build_still $d/build | sed "s/^/$1: /"; echo $d > $S/v2/64/pp_$1.dir
