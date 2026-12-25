#!/bin/bash
# sheet.sh <out.png> <columns> <cell> <names or prefixes…>: draws the port's own SVGs of these names large on one sheet
S=/tmp/claude-0/s/686048721286/scratchpad; P=/home/user/ntraholic-vita-port/port; out=$1; col=$2; cell=$3; shift 3; T=$(mktemp -d $S/v2/65/art.XXXXXX)
for f in skin.py toys.py; do [ -f $P/art/$f ] && $S/venv/bin/python -I $P/art/$f $T > $T/log.$f; done
grep -E "^($(echo "$@" | tr ' ' '|'))" $T/jobs.txt > $T/j2; mv $T/j2 $T/jobs.txt; awk -v c=$cell '{s=c/($2>$3?$2:$3); printf "%s %d %d\n",$1,$2*s,$3*s}' $T/jobs.txt > $T/j2; mv $T/j2 $T/jobs.txt
NODE_PATH=$(npm root -g) node $P/art/render.js $T $P/fonts && $S/venv/bin/python -I - $T $out $col $cell <<'PY'
import sys; from PIL import Image
t,out,col,cell=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); names=[l.split()[0] for l in open(t+'/jobs.txt')]
rows=(len(names)+col-1)//col; im=Image.new('RGB',(col*(cell+12)+12,rows*(cell+12)+12),(70,60,80))
for i,n in enumerate(names): p=Image.open(f'{t}/{n}.png'); im.paste(p,(12+i%col*(cell+12)+(cell-p.width)//2,12+i//col*(cell+12)+(cell-p.height)//2),p)
im.save(out); print(len(names),'drawings',im.size)
PY
