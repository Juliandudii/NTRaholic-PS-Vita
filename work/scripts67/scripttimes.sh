#!/bin/bash
# scripttimes.sh <program folder> <out dir> < list of test scripts: plays the scripts of the PC test program on the timing model (env PAR, MAX pictures of each)
S=/tmp/claude-0/s/686048721286/scratchpad; cd $S; export S B=$1 o=$2 MAX=${MAX:-3000}; mkdir -p $o
one() { f=$1; n=$(basename $(dirname $f))_$(basename $f .txt); [ -s $o/$n.tsv ] && return; python3 -I scripts61/simscript.py $f > $o/$n.cmd; e=$(head -1 $o/$n.cmd | cut -d' ' -f1); e=$((e+40)); [ $e -gt $MAX ] && e=$MAX; BIN=$S/$B L=0 T=1800 ./prof2.sh st_$n 60 $e ${SV:-$S/sv_A} "$(sed -n 2p $o/$n.cmd)" > $o/$n.sum 2>&1; r=$?; mv a9/r/st_$n.tsv $o/$n.tsv 2>/dev/null; cp simg/p_st_$n/log $o/$n.log; }; export -f one
xargs -P ${PAR:-4} -I{} bash -c 'one {}'; ls $o/*.tsv | wc -l
