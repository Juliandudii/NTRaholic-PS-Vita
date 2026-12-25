#!/bin/bash
# vis.sh <suffix> <lines "story_name|tick|before">...: times single pictures of stories again; one line each with the slowest of the three pictures around it
S=/tmp/claude-0/s/686048721286/scratchpad; x=$1; shift; export S x
one() { IFS='|' read -r id t b <<< "$1"; k=${id%%_*}; n=${id#*_}; case $n in night_market*) sc=1;; hot_spring*) sc=7;; *) sc=2;; esac; case $k in replay7) sc=7;; replay*) sc=2;; esac; go=""; [ $sc != 2 ] && go="300 scene $sc;"; c="460 story $n"; [ ${k:0:6} = replay ] && c="460 replay $n"
  L=60 T=${T:-400} $S/prof.sh v_$n.$t$x $((t-2)) $((t+2)) $S/sv_A "20 load 2;${go}450 speed 20;$c" > $S/v2/60/vis/$n.$t$x.txt 2>&1; rm -rf $S/simg/p_v_$n.$t$x; grep "^F" $S/a9/r/v_$n.$t$x.tsv | awk -F'\t' -v n="$n $t: before $b, now" '{v=$3/444000; if (v>m) {m=v; at=$2}} END {printf "%s %.1f (at %d)\n", n, m, at}'; }
export -f one; mkdir -p $S/v2/60/vis; printf '%s\n' "$@" | xargs -P ${PAR:-4} -I{} bash -c 'one "$1"' _ {}
