#!/bin/bash
# realtimes.sh <out dir> < list of "scene kind name": times whole stories and replays, each in the place where the game shows it; one line per run
S=/tmp/claude-0/s/686048721286/scratchpad; o=$1; mkdir -p $o
one() { sc=$1 k=$2 n=$3; id=${k}_${n}_$sc; [ -s $o/$id.tsv ] && return; go=""; [ $sc != 2 ] && go="300 scene $sc;"; t0=$(date +%s); L=0 T=${T:-900} $S/prof.sh all_$id 440 ${FR:-9000} $S/sv_A "20 load 2;${go}450 speed ${STEP:-20};460 $k $n;470 quit x" > $o/$id.sum 2>&1; mv $S/a9/r/all_$id.tsv $o/$id.tsv; cp $S/simg/p_all_$id/log $o/$id.log; cp $S/simg/p_all_$id/pixels.txt $o/$id.draws 2>/dev/null; rm -rf $S/simg/p_all_$id
  grep "^F" $o/$id.tsv | awk -F'\t' -v n=$id -v s=$(( $(date +%s) - t0 )) -v f="$(grep -c "finished after" $o/$id.log)" '{v=$3/444000; t+=v; k++; if (v>m) m=v; if (v>16.67) {b++; l=l sprintf(" %d:%.0f",$2,v)}} END {printf "%s frames %d avg %.1f max %.0f over %d finished %s (%d s)%s\n", n, k, t/k, m, b+0, f, s, l}'; }
export -f one; export S o T FR STEP; xargs -P ${PAR:-4} -L1 bash -c 'one "$1" "$2" "$3"' _
