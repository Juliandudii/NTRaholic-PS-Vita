#!/bin/bash
# letters.sh <out dir> <test scripts...>: which letters each script needs, one file for each script (4 at a time)
S=/tmp/claude-0/s/686048721286/scratchpad; export S o=$(realpath $1); shift
one() { f=$1; n=$(basename $(dirname $f))_$(basename $f .txt); d=$(mktemp -d $o/run.XXXXXX); cp -r ${SV:-$S/sv_A} $d/save; e=$(($(grep -oE '^[0-9]+' $f | tail -1)+10)); grep -v " shot " $f > $d/s.txt; rm -f $o/$n.let; (cd $S; LETTERS=$o/$n.let PLAIN=1 GAME_FAST=1 T=100 N=4000 CLOCK=1766430000 bash run.sh --shots $d --save $d/save --scene 0 --frames $e --script $d/s.txt > $d/log 2>&1); [ -s $o/$n.let ] || echo "$n: nothing"; }; export -f one
printf '%s\n' "$@" | xargs -P 4 -I{} bash -c 'one {}'
