#!/bin/bash
# shotpair.sh <build A> <build B> <script> <frame>...: takes pictures at these frames with both programs (steady clocks) and says where they differ; folder with A_<n>.png and B_<n>.png
S=/tmp/claude-0/s/686048721286/scratchpad; A=$1 B=$2 f=$3; shift 3; o=$(mktemp -d $S/v2/67/sp.XXXXXX); { grep -v " shot " $f; for n in "$@"; do echo "$n shot X_$n"; done; } | sort -n -s -k1,1 > $o/s.txt; e=0; for n in "$@"; do [ $n -gt $e ] && e=$n; done
for b in A B; do mkdir -p $o/$b; cp -r ${SV:-$S/sv_T} $o/$b/sv; p=$A; [ $b = B ] && p=$B; w=/home/user/ntraholic-vita-port/port; export TAILOR=${TAILA:-tailor}; [ $b = B ] && export TAILOR=tailor; (cd $w; PLAIN=${PLAIN:-1} SHAPES=1000000000 CLOCK=1766430000 GAME_SEED=5 HASHES=$o/$b/h EVERY=1 GAME_FAST=1 LP_NUM_THREADS=1 LOADER=100000,100000 SPARE=95 timeout 900 $S/$p/ntraholic $S/vnew --save $o/$b/sv --shots $o/$b --scene 0 --frames $((e+3)) --fps 60 --script $o/s.txt > $o/$b/log 2>&1) & done; wait; echo $o
$S/venv/bin/python -I - $o "$@" <<'P'
import sys
from PIL import Image, ImageChops
o=sys.argv[1]
for n in sys.argv[2:]:
    a,b=[Image.open('%s/%s/X_%s.png'%(o,q,n)).convert('RGB') for q in 'AB']; c=ImageChops.difference(a,b); g=c.convert('L').point(lambda v:255 if v else 0); print(n,c.getbbox(),'most',max(m for _,m in c.getextrema()),'points',sum(1 for v in g.getdata() if v))
P
