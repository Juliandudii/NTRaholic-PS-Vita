#!/bin/bash
# heaprate.sh <program folder> <ticks> <file with lines "name|script">: how much memory is handed out in 300 pictures (KB), in different places
S=/tmp/claude-0/s/686048721286/scratchpad; cd $S; export S B=$1 N=$2
one() { n=${1%%|*} q=${1#*|}; BIN=$S/$B T=1500 L=0 ./prof2.sh hp_$n $((N-2)) $N $S/sv_A "$q" > v2/64/hp_$n.sum 2>&1; echo "$n: $(grep -a '^\[heap\]' simg/p_hp_$n/log | sed 's/\[heap\] //; s/ KB.*//' | tr '\n' ' ') | $(grep -a '^\[gc\]' simg/p_hp_$n/log | tail -n +3 | tr '\n' ' ' | cut -c1-200)"; }; export -f one
xargs -d '\n' -P 4 -I{} bash -c 'one "{}"' < $3
