#!/bin/bash
# shotsall.sh <build A> <build B> <list of scripts>: plays each script with both programs (steady clocks) and compares the pictures the script itself takes; one line per script that differs by more than small steps at edges
S=/tmp/claude-0/s/686048721286/scratchpad; export S A=$1 B=$2; export o=$(mktemp -d $S/v2/65/sa.XXXXXX); echo $o
one() { f=$1; n=$(basename $(dirname $f))_$(basename $f .txt); e=$(($(grep -oE '^[0-9]+' $f | sort -n | tail -1)+4)); for q in A B; do p=$A; [ $q = B ] && p=$B; d=$o/$n.$q; mkdir -p $d; cp -r ${SV:-$S/sv_T} $d/sv; (cd /home/user/ntraholic-vita-port/port; PLAIN=1 SHAPES=1000000000 CLOCK=1766430000 GAME_SEED=5 EVEN=1 GAME_FAST=1 LP_NUM_THREADS=1 LOADER=100000,100000 SPARE=95 DRAW_EVERY=${DE:-1000} timeout 900 $S/$p/ntraholic $S/vnew --save $d/sv --shots $d --scene 0 --frames $e --fps 60 --script $f > $d/log 2>&1); done
$S/venv/bin/python -I - $o $n <<'P'
import sys, glob, os
import numpy as np
from PIL import Image
o,n=sys.argv[1:]; r=[]
for f in sorted(glob.glob('%s/%s.A/*.png'%(o,n))):
    g=f.replace('.A/','.B/')
    if not os.path.exists(g): r.append((os.path.basename(f),'missing')); continue
    a,b=[np.asarray(Image.open(q).convert('RGB')).astype(int) for q in (f,g)]; d=abs(a-b).max(axis=2); r.append((os.path.basename(f)[:-4],int(d.max()),int((d>24).sum()),int((d>4).sum())))
print(n,len(r),'pictures; most',max([x[1] for x in r if x[1]!='missing'] or [0]),'; points over 24:',' '.join('%s:%d'%(x[0],x[2]) for x in r if len(x)>2 and x[2]) or '-')
P
}; export -f one; xargs -P ${PAR:-3} -I{} bash -c 'one {}' < $3
