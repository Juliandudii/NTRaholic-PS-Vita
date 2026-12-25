#!/bin/bash
# two.sh "<variant program or ntraholic>|<run>|<from>|<to>|<commands>": times one run of one program; prints average, slowest and the first pictures
S=/tmp/claude-0/s/686048721286/scratchpad; cd $S; IFS='|' read -r v r a b c <<< "$1"; n=${r}_$v
if [ $v = ntraholic ]; then T=${T:-700} L=0 ./prof.sh $n $a $b $S/sv_A "$c" > /dev/null 2>&1; else VAR=$v T=${T:-700} L=0 scripts61/profvar.sh $n $a $b $S/sv_A "$c" > /dev/null 2>&1; fi
grep "^F" a9/r/$n.tsv | awk -v n="$n" '{v=$3/444000; t+=v; k++; if(v>m)m=v; if(k<=8) l=l sprintf(" %.1f",v)} END{printf "%-26s %3d pictures, average %.2f, slowest %.2f, first:%s\n", n, k, t/k, m, l}'
