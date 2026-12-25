#!/bin/bash
# storyhash.sh <build A> <build B> <pictures> < list "scene kind name": the same story in both programs, every picture compared by its check number (nobody looks at them); env PAR
S=/tmp/claude-0/s/686048721286/scratchpad; cd $S; export S A=$1 B=$2 N=$3; export o=$(mktemp -d $S/v2/64/sh.XXXXXX); echo $o
one() { sc=$1 k=$2 n=$3; w=$(mktemp -d $o/w.XXXXXX); { echo "20 load 2"; [ $sc != 2 ] && echo "300 scene $sc"; echo "450 bot speed 20"; echo "460 bot $k $n"; } > $w/s.txt
  for b in $A $B; do mkdir $w/$b; cp -r $S/sv_A $w/$b/sv; (cd /home/user/ntraholic-vita-port/port; BOT_QUIT=1 SHAPES=1000000000 CLOCK=1766430000 GAME_SEED=5 HASHES=$w/h_$b EVERY=1 SIZE=4 GAME_FAST=1 LP_NUM_THREADS=1 LOADER=100000,100000 SPARE=95 timeout 3000 nice -n 6 $S/$b/ntraholic $S/vnew --save $w/$b/sv --scene 0 --frames $N --fps 60 --script $w/s.txt > $w/log_$b 2>&1); done
  python3 -I - $w/h_$A $w/h_$B "$sc $k $n" <<'P'
import sys
a,b=[[l.split() for l in open(f)] for f in sys.argv[1:3]]; n=min(len(a),len(b)); d=[int(a[i][0]) for i in range(n) if a[i]!=b[i]]; r=[]
for t in d:
    if r and t==r[-1][1]+1: r[-1][1]=t
    else: r.append([t,t])
print('%s: %d of %d different %s%s' % (sys.argv[3], len(d), n, ' '.join('%d-%d'%tuple(x) for x in r[:8]), ' LENGTHS %d %d'%(len(a),len(b)) if len(a)!=len(b) else ''))
P
}; export -f one
xargs -P ${PAR:-2} -L1 bash -c 'one "$1" "$2" "$3"' _
