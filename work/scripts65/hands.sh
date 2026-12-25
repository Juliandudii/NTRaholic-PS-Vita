#!/bin/bash
# hands.sh <frames> <save:scene:seed>...: random use of all inputs; env B= program, OPTS=
S=/tmp/claude-0/s/686048721286/scratchpad; fr=$1; shift; d=$S/v2/60/hands; mkdir -p $d; export fr S d; cd /home/user/ntraholic-vita-port/port
one() { IFS=: read -r s c k <<< "$1"; f=$d/$s-$c-$k${X}; rm -rf $f.save; cp -r $S/sv_$s $f.save; { [ $c != 0 ] && echo "20 load 2"; [ $c != 0 ] && [ $c != 2 ] && echo "460 scene $c"; echo "$([ $c = 0 ] && echo 60 || echo 700) bot hands $k"; } > $f.txt; PLAIN=1 GAME_FAST=1 LP_NUM_THREADS=1 CLOCK=1766430000 timeout ${T:-200} ${B:-$S/build/ntraholic} $S/vdata --shots $S/shots --save $f.save --scene 0 --frames $fr --script $f.txt > $f.log 2>&1; r=$?; rm -rf $f.save; echo "$1 exit $r; $(grep "hands:" $f.log | cut -c7-330)"; }
export -f one; printf "%s\n" "$@" | xargs -P${PAR:-4} -I{} bash -c 'one {}'
