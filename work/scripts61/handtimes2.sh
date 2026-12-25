#!/bin/bash
# handtimes.sh <out dir> <ticks> <save:scene:seed>...: random use of all inputs on the timing model, with the graphics chip's work of the very same pictures; one line per run
S=/tmp/claude-0/s/686048721286/scratchpad; export o=$1 t=$2 S; shift 2; mkdir -p $o
one() { IFS=: read -r s c k <<< "$1"; q=""; [ $c != 0 ] && q="20 load 2;"; [ $c != 0 ] && [ $c != 2 ] && q="${q}460 scene $c;"; a=700; [ $c = 0 ] && a=60; id=hands_$s-$c-$k; n=$((a+t)); SIM_PIX=1 L=0 T=2400 $S/prof2.sh all_$id $((a-20)) $n $S/sv_$s "$q$a hands $k" > $o/$id.sum 2>&1; mv $S/a9/r/all_$id.tsv $o/$id.tsv; cp $S/simg/p_all_$id/log $o/$id.log; cp $S/simg/p_all_$id/pixels.txt $o/$id.px; cp $o/$id.px $o/$id.draws; echo "$id $(cut -c1-140 $o/$id.sum | head -1)"; }
export -f one; printf "%s\n" "$@" | xargs -P ${PAR:-2} -I{} bash -c 'one {}'
