#!/bin/bash
# ab.sh <dir> <names...>: runs test scripts with the program from before (build_old) and the new one, and compares all pictures by numbers (P= empty: with the game's real pictures)
S=/tmp/claude-0/s/686048721286/scratchpad; d=$(realpath $1); shift; mkdir -p $d/old $d/new
one() { w=$1; n=$2; rm -rf $d/$w/sv_$n; cp -r ${SV:-$S/sv_A} $d/$w/sv_$n; f=$(($(grep -oE '^[0-9]+' $d/$n.txt | tail -1)+10)); b=build; v=vdata; [ $w = old ] && { b=build_old; v=vdata_plain; }; p=/home/user/ntraholic-vita-port/port; [ $w = old ] && p=$S/v2/new/port_before60; (cd $p; [ "${P-1}" = 1 ] && export PLAIN=1 || unset PLAIN; GAME_FAST=1 CLOCK=1766430000 GAME_SEED=${GAME_SEED:-5} timeout ${T:-100} $S/$b/ntraholic $S/$v --shots $d/$w --save $d/$w/sv_$n --scene 0 --frames $f --script $d/$n.txt > $d/$w/$n.log 2>&1); }
for n in "$@"; do one old $n & one new $n & while [ $(jobs -r | wc -l) -ge 4 ]; do sleep .05; done; done; wait
$S/venv/bin/python -I $S/scripts/cmpab.py $d "$@"
