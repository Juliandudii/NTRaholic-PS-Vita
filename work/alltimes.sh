#!/bin/bash
# alltimes.sh <out dir> <kind:name...>: times whole stories, replays and chats on the model of the console's processor; one line per run
S=/tmp/claude-0/s/686048721286/scratchpad; o=$1; shift; mkdir -p $o
one() { k=${1%%:*}; n=${1#*:}; id=${k}_$n; case $n in night_market*) sc=1;; hot_spring*) sc=7;; *) sc=2;; esac; case $k in replay7) sc=7;; replay*) sc=2;; esac
  go=""; [ $sc != 2 ] && go="300 scene $sc;"; case $k in story) c="460 story $n";; replay*) c="460 replay $n";; chat) c="460 chat $n";; esac
  t0=$(date +%s); L=0 T=${T:-560} $S/prof.sh all_$id 440 ${FR:-9000} $S/sv_A "20 load 2;${go}450 speed ${STEP:-20};$c;470 quit x" > $o/$id.sum 2>&1; mv $S/a9/r/all_$id.tsv $o/$id.tsv; cp $S/simg/p_all_$id/log $o/$id.log; rm -rf $S/simg/p_all_$id
  grep "^F" $o/$id.tsv | awk -F'\t' -v n=$id -v s=$(( $(date +%s) - t0 )) -v f="$(grep -c "finished after" $o/$id.log)" '{v=$3/444000; t+=v; k++; if (v>m) m=v; if (v>16.67) {b++; l=l sprintf(" %d:%.0f",$2,v)}} END {printf "%s frames %d avg %.1f max %.0f over %d finished %s (%d s)%s\n", n, k, t/k, m, b+0, f, s, l}'; }
export -f one; export S o T FR STEP; printf '%s\n' "$@" | xargs -P ${PAR:-4} -I{} bash -c 'one "$1"' _ {}
