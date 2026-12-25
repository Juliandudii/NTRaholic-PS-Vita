#!/bin/bash
# windows.sh <program folder> <out dir> <ticks> <scene>...: opens every closed window of a place once on the timing model; then the slowest ones
S=/tmp/claude-0/s/686048721286/scratchpad; cd $S; export S B=$1 o=$2 t=$3; shift 3; mkdir -p $o
one() { c=$1; q="20 load 2;"; a=700; [ $c = 0 ] && { q=""; a=100; }; [ $c != 0 ] && [ $c != 2 ] && q="${q}460 scene $c;"; BIN=$S/$B L=0 T=3000 ./prof2.sh win_$c $a $((a+t)) $S/sv_A "${q}$a windows 5" > $o/win_$c.sum 2>&1; cp a9/r/win_$c.tsv $o/win_$c.tsv; cp simg/p_win_$c/log $o/win_$c.log; echo "scene $c: $(grep -a '^\[bot\] windows' $o/win_$c.log | tr '\n' ' ')"; }; export -f one
printf "%s\n" "$@" | xargs -P ${PAR:-2} -I{} bash -c 'one {}'
