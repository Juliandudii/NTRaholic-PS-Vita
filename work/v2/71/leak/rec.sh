#!/bin/bash
# rec.sh <name> <rounds before mark 1> <rounds> : places again and again with the allocation recorder
S=/tmp/claude-0/s/686048721286/scratchpad; cd $S; Q="20 load 2"; t=460; k=0; for r in $(seq 1 $(($2+$3))); do for c in ${PL:-1 7 2}; do Q="$Q;$t scene $c"; t=$((t+230)); done; [ $r = $2 ] && Q="$Q;$((t-4)) mem 1"; [ $r = $(($2+$3)) ] && Q="$Q;$((t-4)) mem 2"; done
T=${T:-115} bash v2/70/mem/run.sh $1 $((t+5)) $S/sv_A "$Q"; grep "\[mem\]" v2/70/mem/$1.log
