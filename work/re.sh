#!/bin/bash
# re.sh <dir> <names...>: runs test scripts with the reference program (old way of drawing and of keeping pictures) and the present one with the game's real pictures, and compares all pictures by numbers; equal ones are deleted at once
S=/tmp/claude-0/s/686048721286/scratchpad; d=$(realpath $1); k=$(basename $d); o=$S/v2/61/re/$k; mkdir -p $o; shift
one() { d=$1; o=$2; n=$3; S=/tmp/claude-0/s/686048721286/scratchpad; f=$(($(grep -oE '^[0-9]+' $d/$n.txt | tail -1)+10)); for w in ref new; do q=$o/$w.$n; rm -rf $q; mkdir -p $q; cp -r ${SV:-$S/sv_A} $q/sv; p=/home/user/ntraholic-vita-port/port; b=build; a=111; [ $w = ref ] && { [ "$REFB" = build ] || { p=$S/v2/61/refport; b=build_ref; }; a=${REFAREA:-111}; }; (cd $p; unset PLAIN; AREA=$a GAME_FAST=1 CLOCK=1766430000 GAME_SEED=5 timeout ${T:-100} $S/$b/ntraholic $S/vdata --shots $q --save $q/sv --scene 0 --frames $f --script $d/$n.txt > $q/log 2>&1); done
  $S/venv/bin/python -I - $o $n <<'P'
import sys,os,glob,numpy as np
from PIL import Image
o,n=sys.argv[1:]; a=o+'/ref.'+n; b=o+'/new.'+n; c=0; bad=[]
for f in sorted(glob.glob(a+'/*.png')):
    q=b+'/'+os.path.basename(f)
    if not os.path.exists(q): bad.append(os.path.basename(f)+' missing'); continue
    x=np.asarray(Image.open(f).convert('RGB')).astype(int); y=np.asarray(Image.open(q).convert('RGB')).astype(int); c+=1; e=np.abs(x-y).max(2)
    if e.max()>2: ys,xs=np.where(e>2); bad.append('%s: largest %d, %d pixels, x %d-%d y %d-%d'%(os.path.basename(f)[:-4],e.max(),(e>2).sum(),xs.min(),xs.max(),ys.min(),ys.max()))
    else: os.remove(f); os.remove(q)
m=len(glob.glob(b+'/*.png'))
ex=[sum('xception]' in l for l in open(w+'/log',errors='replace')) for w in (a,b)]
print(n,c,'pictures',('exceptions %d %d'%tuple(ex)) if ex[0]!=ex[1] else '','DIFFERENT '+' | '.join(bad) if bad else 'same')
P
}
export -f one; for n in "$@"; do printf '%s\0' "$n"; done | xargs -0 -P 4 -I{} bash -c 'one "$0" "$1" "$2"' $d $o {}
