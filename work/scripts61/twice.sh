#!/bin/bash
# twice.sh "<scene> <kind> <name>" <every> <max> <program A:folder of its port:data> <program B:...>: the same story with two programs, compared by numbers
S=/tmp/claude-0/s/686048721286/scratchpad; read -r sc k n <<< "$1"; ev=$2; last=$3; d=$(mktemp -d $S/v2/62/cc.XXXX)
( echo "20 load 2"; [ $sc != 2 ] && echo "300 scene $sc"; echo "450 bot speed ${SPEED:-20}"; echo "460 bot $k $n"; [ -n "$HIDE" ] && echo "$HIDE"; for ((i=${FROM:-480};i<last;i+=ev)); do echo "$i shot s$i"; done ) | sort -s -n -k1,1 > $d/t
go() { IFS=: read -r b p v <<< "$2"; cp -r $S/sv_A $d/sv_$1; mkdir $d/$1; (cd $p; unset PLAIN; export $3; AREA=111 GAME_FAST=1 CLOCK=1766430000 BOT_QUIT=1 GAME_SEED=5 timeout ${T:-400} $S/$b/ntraholic $S/$v --shots $d/$1 --save $d/sv_$1 --scene 0 --frames $last --script $d/t > $d/$1.log 2>&1); }
go a "$4" "${VA:-X=1}" & go b "$5" "${VB:-X=1}" & wait
$S/venv/bin/python -I - $d $sc $n <<'P'
import sys,os,glob,numpy as np
from PIL import Image
d,sc,n=sys.argv[1:]; c=same=near=0
for f in sorted(glob.glob(d+'/a/*.png'),key=lambda s:int(os.path.basename(s)[1:-4])):
    q=d+'/b/'+os.path.basename(f)
    if not os.path.exists(q): print(os.path.basename(f),'missing'); continue
    x=np.asarray(Image.open(f).convert('RGB')).astype(int); y=np.asarray(Image.open(q).convert('RGB')).astype(int); c+=1; e=np.abs(x-y).max(2); m=int(e.max()); same+=m==0; near+=0<m<=2
    if m>2: ys,xs=np.where(e>2); print('   ',n,os.path.basename(f)[:-4],'largest',m,'pixels over 2:',int((e>2).sum()),'x',xs.min(),xs.max(),'y',ys.min(),ys.max())
print(n,c,'pictures',same,'the same',near,'within 2')
P
rm -rf "$d"
