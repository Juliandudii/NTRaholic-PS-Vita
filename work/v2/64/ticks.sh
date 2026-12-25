#!/bin/bash
# ticks.sh <program folder> <name> <from> <to> <save|-> "<bot script>" [limit]: times these pictures on the model and lists the slowest
S=/tmp/claude-0/s/686048721286/scratchpad; cd $S; BIN=$S/$1 T=1800 L=0 ./prof2.sh $2 $3 $4 $5 "$6" > v2/64/$2.sum 2>&1; python3 -I a9/sum.py a9/r/$2.tsv 200 > v2/64/$2.txt; echo "== $2: $(head -1 v2/64/$2.txt | cut -c1-110)"; python3 -I - $2 ${7:-12} <<'P'
import sys
F={}
for l in open('/tmp/claude-0/s/686048721286/scratchpad/a9/r/%s.tsv'%sys.argv[1],errors='replace'):
    q=l.split()
    if q and q[0]=='F': F[int(q[1])]=int(q[2])/444e3
b=[(round(v,1),t) for t,v in F.items() if v>float(sys.argv[2])]; print('  ',len(b),'over',sys.argv[2],'ms:', ' '.join('%d:%.1f'%(t,v) for v,t in sorted(b,reverse=True)[:14]))
P
