#!/bin/bash
# hashpair.sh <build A> <build B> <script file>...: plays test scripts in both programs, every picture is compared by its check number (env N most pictures, SV save folder)
S=/tmp/claude-0/s/686048721286/scratchpad; cd $S; export S; export A=$1 B=$2; shift 2; export o=$(mktemp -d $S/v2/65/hp.XXXXXX)
one() { f=$1; b=$2; n=$(basename $(dirname $f))_$(basename $f .txt); w=$(mktemp -d $o/w.XXXXXX); cp -r ${SV:-$S/sv_T} $w/sv; grep -v " shot " $f > $w/s.txt; e=$(grep -oE '^[0-9]+' $f | tail -1); e=$((e+40)); [ $e -gt ${N:-2500} ] && e=${N:-2500}; (cd /home/user/ntraholic-vita-port/port; SHAPES=1000000000 CLOCK=1766430000 GAME_SEED=5 HASHES=$o/$n.$b EVERY=1 GAME_FAST=1 LP_NUM_THREADS=1 LOADER=100000,100000 SPARE=95 timeout 900 $S/$b/ntraholic $S/vnew --save $w/sv --scene 0 --frames $e --fps 60 --script $w/s.txt > $o/$n.$b.log 2>&1); echo "$n $b $?" >> $o/exit; }; export -f one
for f in "$@"; do echo $f $A; echo $f $B; done | xargs -P ${PAR:-4} -L1 bash -c 'one $0 $1'; grep -v " 0$" $o/exit; echo $o
python3 -I - $o $A $B <<'P'
import sys, glob, os
o,A,B=sys.argv[1:]; tot=bad=0
for f in sorted(glob.glob(o+'/*.'+A)):
    n=os.path.basename(f)[:-len(A)-1]; a=[l.split() for l in open(f)]; b=[l.split() for l in open(o+'/'+n+'.'+B)]; m=min(len(a),len(b)); d=[a[i][0] for i in range(m) if a[i]!=b[i]]; tot+=m; bad+=len(d)
    if d or len(a)!=len(b): print(n,len(a),len(b),'different',len(d),' '.join(d[:12]))
print('pictures',tot,'different',bad)
P
