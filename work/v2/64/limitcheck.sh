#!/bin/bash
# limitcheck.sh <build> <scene>...: the same program with and without the limit for new interface parts per picture; tells how long after the opening of a window the pictures differ
S=/tmp/claude-0/s/686048721286/scratchpad; cd $S; export S B=$1; shift; export o=$(mktemp -d $S/v2/64/lc.XXXXXX)
one() { c=$1 b=$2; w=$(mktemp -d $o/w.XXXXXX); cp -r $S/sv_A $w/sv; { [ $c != 0 ] && echo "20 load 2"; [ $c != 0 ] && [ $c != 2 ] && echo "460 scene $c"; echo "$([ $c = 0 ] && echo 100 || echo 700) bot windows ${W:-12}"; } > $w/s.txt; x=$([ $b = all ] && echo 1000000000 || echo 4000); (cd /home/user/ntraholic-vita-port/port; SHAPES=$x CLOCK=1766430000 GAME_SEED=5 HASHES=$o/h_${c}_$b EVERY=1 GAME_FAST=1 LP_NUM_THREADS=1 LOADER=100000,100000 SPARE=95 timeout 1500 $S/$B/ntraholic $S/vnew --save $w/sv --scene 0 --frames ${T:-3000} --fps 60 --script $w/s.txt > $o/log_${c}_$b 2>&1); echo "$c $b: $?" >> $o/exit; }; export -f one
for c in "$@"; do echo $c all; echo $c few; done | xargs -P 4 -L1 bash -c 'one $0 $1'; echo "$o $(tr '\n' ' ' < $o/exit)"
for c in "$@"; do python3 -I - $o/h_${c}_all $o/h_${c}_few $o/log_${c}_few <<'P'
import sys, collections
a,b=[ [l.split() for l in open(f)] for f in sys.argv[1:3]]; n=min(len(a),len(b)); d=[int(a[i][0]) for i in range(n) if a[i]!=b[i]]; w=[int(l.split()[1]) for l in open(sys.argv[3],errors='replace') if l.startswith('[window]')]
c=collections.Counter(); far=[]
for t in d:
    k=max([x for x in w if x<=t],default=-1); c[t-k]+=1
    if t-k>4: far.append(t)
print(sys.argv[1].split('/')[-1], n, 'pictures,', len(d), 'different; pictures since the opening:', dict(sorted(c.items())), 'later ones:', far[:20])
P
done
