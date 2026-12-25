#!/bin/bash
# winhash.sh <build A> <build B> <scene>...: opens every closed window of a place in both programs, every picture is compared by its check number (nobody looks at them)
S=/tmp/claude-0/s/686048721286/scratchpad; cd $S; export S; A=$1 B=$2; shift 2; export o=$(mktemp -d $S/v2/64/wh.XXXXXX)
one() { c=$1 b=$2; w=$(mktemp -d $o/w.XXXXXX); cp -r $S/sv_A $w/sv; { [ $c != 0 ] && echo "20 load 2"; [ $c != 0 ] && [ $c != 2 ] && echo "460 scene $c"; echo "$([ $c = 0 ] && echo 100 || echo 700) bot windows ${W:-5}"; } > $w/s.txt; (cd /home/user/ntraholic-vita-port/port; SHAPES=${SHAPES-1000000000} CLOCK=${CLOCK:-1766430000} GAME_SEED=5 HASHES=$o/h_${c}_$b EVERY=1 GAME_FAST=1 LP_NUM_THREADS=1 LOADER=100000,100000 SPARE=95 timeout 1500 ${FIXED:+setarch -R} $S/$b/ntraholic $S/vnew --save $w/sv --scene 0 --frames ${T:-3000} --fps 60 --script $w/s.txt > $o/log_${c}_$b 2>&1); echo "$c $b: $?" >> $o/exit; }; export -f one
for c in "$@"; do echo $c $A; echo $c $B; done | xargs -P 4 -L1 bash -c 'one $0 $1'; echo "$o $(tr '\n' ' ' < $o/exit)"
for c in "$@"; do python3 -I - $o/h_${c}_$A $o/h_${c}_$B $o/log_${c}_$A <<'P'
import sys
a,b=[ [l.split() for l in open(f)] for f in sys.argv[1:3]]; n=min(len(a),len(b)); d=[a[i][0] for i in range(n) if a[i]!=b[i]]; w=[int(l.split()[1]) for l in open(sys.argv[3],errors='replace') if l.startswith('[window]')]
r=[]
for t in d:
    if r and int(t)==r[-1][1]+1: r[-1][1]=int(t)
    else: r.append([int(t),int(t)])
print(sys.argv[1].split('/')[-1], len(a), len(b), 'pictures,', len(d), 'different:', ' '.join('%d-%d'%tuple(x) for x in r[:25]), '| windows', len(w))
P
done
