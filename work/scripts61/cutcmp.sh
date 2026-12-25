#!/bin/bash
# cutcmp.sh "<scene> <kind> <name>" [every] [variable that switches the new way off]: draws a story twice, with and without the new way, and compares the pictures by numbers; nothing is kept
S=/tmp/claude-0/s/686048721286/scratchpad; read -r sc k n <<< "$1"; ev=${2:-40}; var=${3:-NOCUTS}; d=$(mktemp -d $S/v2/62/cc.XXXX); last=$(wc -l < $S/v2/62/pcpix/${k}_${n}_$sc.px 2>/dev/null || echo 3000); [ $last -lt 600 ] && last=3500; last=$((last+${EXTRA:-0})); [ $last -gt ${MAX:-6000} ] && last=${MAX:-6000}
( echo "20 load 2"; [ $sc != 2 ] && echo "300 scene $sc"; echo "450 bot speed ${SPEED:-20}"; echo "460 bot $k $n"; for ((i=480;i<last;i+=ev)); do echo "$i shot s$i"; done ) > $d/t
for w in a b; do cp -r $S/sv_A $d/sv_$w; mkdir $d/$w; done; cd /home/user/ntraholic-vita-port/port
go() { AREA=111 GAME_FAST=1 CLOCK=1766430000 BOT_QUIT=1 GAME_SEED=5 timeout ${T:-400} $S/${B:-build}/ntraholic ${DATA:-$S/vdata} --shots $d/$1 --save $d/sv_$1 --scene 0 --frames $last --script $d/t > $d/$1.log 2>&1; }
(unset PLAIN; export $var=1; go a) & (unset PLAIN; go b) & wait
$S/venv/bin/python -I - $d $sc $n <<'P'
import sys,os,glob,numpy as np
from PIL import Image
d,sc,n=sys.argv[1:]; c=0; same=0; worst=(0,'',0); near=0; miss=0; big=0
for f in sorted(glob.glob(d+'/a/*.png')):
    q=d+'/b/'+os.path.basename(f)
    if not os.path.exists(q): miss+=1; continue
    x=np.asarray(Image.open(f).convert('RGB')).astype(int); y=np.asarray(Image.open(q).convert('RGB')).astype(int); c+=1; e=np.abs(x-y).max(2); m=int(e.max())
    if m==0: same+=1
    elif m<=2: near+=1
    if m>2: big+=1; print('   ',n,os.path.basename(f)[:-4],'largest',m,'pixels over 2:',int((e>2).sum()),'x',np.where(e>2)[1].min(),np.where(e>2)[1].max(),'y',np.where(e>2)[0].min(),np.where(e>2)[0].max())
    if m>worst[0]: worst=(m,os.path.basename(f)[:-4],int((e>2).sum()))
print('%-28s scene %s: %d pictures, %d the same, %d within 2 of 255, %d more; largest difference %d (%s, %d pixels over 2)%s'%(n,sc,c,same,near,big,*worst,', %d missing'%miss if miss else ''))
P
rm -rf "$d"
