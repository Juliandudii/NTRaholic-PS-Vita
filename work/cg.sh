#!/bin/bash
# cg.sh <name> <from frame> <to frame> <script> [save]: instructions per frame between two frames, and where they go
S=/tmp/claude-0/s/686048721286/scratchpad; cd $S/cg; n=$1; rm -rf $n.save cg.$n.*; cp -r ${5:-$S/sv_A} $n.save; { cat $4; echo "$2 prof 1"; echo "$3 prof 0"; echo "$(($3+1)) stats"; } > $n.txt
timeout ${T:-110} valgrind --tool=callgrind --instr-atstart=no --callgrind-out-file=cg.$n $S/buildcg/ntraholic $S/vdata --shots $S/shots --save $n.save --scene 0 --frames $(($3+3)) --script $n.txt > $n.log 2>&1
f=$(ls -S cg.$n* | head -1); t=$(grep "^totals:\|^summary:" $f | head -1 | awk '{print $2}'); echo "== $n: $((t/($3-$2)/1000)) thousand instructions per frame; $(grep '^\[test\] frame' $n.log | tail -1 | cut -c1-150)"
callgrind_annotate --inclusive=${INC:-no} --threshold=${TH:-80} $f 2>/dev/null | grep -E "^ *[0-9,]+ \(" | sed -E 's/\[[^]]*\]//; s/\?\?\?://; s/\/home[^ ]*\///' | cut -c1-150 | head -${N:-14}
