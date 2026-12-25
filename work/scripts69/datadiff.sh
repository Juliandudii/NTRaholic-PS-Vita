#!/bin/bash
# datadiff.sh <data A> <data B> <scene> <kind> <name> <tick>...: pictures of a story with two data folders, compared by numbers only
S=/tmp/claude-0/s/686048721286/scratchpad; cd $S; A=$1 B=$2 sc=$3 k=$4 n=$5; shift 5; w=$(mktemp -d $S/v2/70/dd.XXXXXX); { echo "20 load 2"; [ $sc != 2 ] && echo "300 scene $sc"; echo "450 bot speed 20"; echo "460 bot $k $n"; for t in "$@"; do echo "$t shot t$t"; l=$t; done; echo "$((l+3)) quit"; } > $w/s.txt
for b in $A $B; do t=$(basename $b); mkdir $w/$t; cp -r $S/sv_A $w/$t/sv; (cd /home/user/ntraholic-vita-port/port; PLAIN=0 SHAPES=1000000000 CLOCK=1766430000 GAME_SEED=5 GAME_FAST=1 LP_NUM_THREADS=1 LOADER=100000,100000 SPARE=95 timeout 100 $S/build/ntraholic $b --shots $w/$t --save $w/$t/sv --scene 0 --frames $((l+10)) --script $w/s.txt > $w/$t.log 2>&1) & done; wait
$S/venv/bin/python -I - $w $(basename $A) $(basename $B) "$@" <<'P'
import sys,numpy as np
from PIL import Image,ImageFile
ImageFile.LOAD_TRUNCATED_IMAGES=True
w,a,b=sys.argv[1:4]
for t in sys.argv[4:]:
    p,q=[np.asarray(Image.open(f'{w}/{x}/t{t}.png').convert('RGB')).astype(int) for x in (a,b)]; d=np.abs(p-q).max(2); m=d>3; ys,xs=np.nonzero(m)
    if not len(ys): print(t,'no point differs by more than 3'); continue
    big=d>40; print(t,'points that differ by more than 3:',len(ys),'by more than 40:',int(big.sum()),'box',(xs.min(),ys.min(),xs.max(),ys.max()),'| there now',p[m].mean(0).round(),'unfilled',q[m].mean(0).round(),'| where large: now',p[big].mean(0).round() if big.any() else '-','unfilled',q[big].mean(0).round() if big.any() else '-','unfilled black',round(float((q[big].max(1)<12).mean()),2) if big.any() else '-')
P
