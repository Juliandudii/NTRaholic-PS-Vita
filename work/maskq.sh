#!/bin/bash
# maskq.sh <factor>: the story pictures with masks of this fineness against the fine reference (numbers only)
S=/tmp/claude-0/s/686048721286/scratchpad; q=$1; d=$S/v2/60/mq/$q; mkdir -p $d
one() { n=$1; rm -rf $d/sv_$n; cp -r $S/sv_A $d/sv_$n; f=$(($(grep -oE '^[0-9]+' $S/v2/60/mref/$n.txt | tail -1)+10)); (cd /home/user/ntraholic-vita-port/port; env -u PLAIN MASKS=$q GAME_FAST=1 CLOCK=1766430000 GAME_SEED=5 timeout 400 $S/build/ntraholic $S/vdata --shots $d --save $d/sv_$n --scene 0 --frames $f --script $S/v2/60/mref/$n.txt > $d/$n.log 2>&1); }
export -f one; export S d q; printf '%s\n' s9 s4 rw h4 s8 b | xargs -P2 -I{} bash -c 'one {}'
$S/venv/bin/python -I - $d <<'P'
import sys,re,glob,os,numpy as np
from PIL import Image
S='/tmp/claude-0/s/686048721286/scratchpad/v2/60/'; L=lambda p:np.asarray(Image.open(p).convert('RGB')).astype(int); t=[0,0,0]
for f in sorted(glob.glob(sys.argv[1]+'/*.png')):
    r=S+'mref/new/'+os.path.basename(f)
    if not os.path.exists(r): continue
    q=np.abs(L(f)-L(r)).max(axis=2); t[0]=max(t[0],q.max()); t[1]+=int((q>8).sum()); t[2]+=int(q.sum())
print(os.path.basename(sys.argv[1]),'largest %d, over 8: %d, sum %d'%tuple(t))
P
