#!/bin/bash
# count.sh <list> <folder>: the graphics chip's work in all stories of a list with the present program, and the number of drawings beside another count (WAS=<folder>)
S=/tmp/claude-0/s/686048721286/scratchpad; cd $S; export BP=${BP:-buildcut} DATA=$S/vnew OUTP=$S/v2/62/$2; mkdir -p $OUTP; PAR=4 scripts61/pcpixall.sh < $1 > $S/v2/62/$2.out 2>&1; N=${N:-14} venv/bin/python -I scripts61/pixall.py $OUTP
[ -n "$WAS" ] && venv/bin/python -I - $S/v2/62/$2 $S/v2/62/$WAS <<'P'
import glob,os,sys
a,b=sys.argv[1:]; d=lambda f:[int(l.split()[-2]) for l in open(f)] if os.path.exists(f) else []
for f in sorted(glob.glob(a+'/*.px')):
    n=os.path.basename(f); x,y=d(f),d(b+'/'+n)
    if x and y: print('%-38s draws average %.0f -> %.0f, most %d -> %d'%(n[:-3],sum(y)/len(y),sum(x)/len(x),max(y),max(x)))
P
