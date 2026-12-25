#!/bin/bash
# one.sh <suffix> <"story tick">...: profile of exactly one picture of a story
S=/tmp/claude-0/s/686048721286/scratchpad; x=$1; shift; export S x
one() { read -r n t <<< "$1"; case $n in night_market*) sc=1;; hot_spring*) sc=7;; *) sc=2;; esac; go=""; [ $sc != 2 ] && go="300 scene $sc;"; L=${L:-90} T=${T:-400} $S/prof.sh o_$n.$t$x $t $((t+1)) $S/sv_A "20 load 2;${go}450 speed 20;460 story $n" > $S/v2/60/vis/one_$n.$t$x.txt 2>&1; rm -rf $S/simg/p_o_$n.$t$x; echo "$n $t: $(grep "^F" $S/a9/r/o_$n.$t$x.tsv | awk -F'\t' '{printf "%.1f ms ", $3/444000}')"; }
export -f one; printf '%s\n' "$@" | xargs -P ${PAR:-4} -I{} bash -c 'one "$1"' _ {}
