#!/bin/bash
# cmp.sh <build A> <build B> <script file>...: every picture of a test script in both programs, compared by check numbers (nobody looks at them)
S=/tmp/claude-0/s/686048721286/scratchpad; export S A=$1 B=$2; shift 2; export o=$(mktemp -d $S/v2/71/leak/c.XXXXXX)
one() { f=$1; w=$(mktemp -d $o/w.XXXXXX); N=$(($(grep -oE '^[0-9]+' $f | sort -n | tail -1)+5)); for b in $A $B; do mkdir $w/$b; cp -r $S/sv_A $w/$b/sv; (cd /home/user/ntraholic-vita-port/port; SHAPES=1000000000 OPTS=morning_report=0 CLOCK=1766430000 GAME_SEED=5 HASHES=$w/h_$b EVERY=${EV:-1} SIZE=4 GAME_FAST=1 LP_NUM_THREADS=1 LOADER=100000,100000 SPARE=95 timeout 3000 $S/$b/ntraholic $S/vnew --save $w/$b/sv --scene 0 --frames $N --fps 60 --script $f > $w/log_$b 2>&1) & done; wait
python3 -I - $w/h_$A $w/h_$B "$(basename $f)" <<'P'
import sys
a,b=[[l.split() for l in open(f)] for f in sys.argv[1:3]]; n=min(len(a),len(b)); d=[int(a[i][0]) for i in range(n) if a[i]!=b[i]]; r=[]
for t in d:
    if r and t==r[-1][1]+1: r[-1][1]=t
    else: r.append([t,t])
print('%s: %d of %d different %s%s' % (sys.argv[3], len(d), n, ' '.join('%d-%d'%tuple(x) for x in r[:8]), ' LENGTHS %d %d'%(len(a),len(b)) if len(a)!=len(b) else ''))
P
}; export -f one
printf '%s\n' "$@" | xargs -P ${PAR:-1} -I{} bash -c 'one {}'
