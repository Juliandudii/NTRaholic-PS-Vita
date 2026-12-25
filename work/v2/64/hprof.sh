#!/bin/bash
# hprof.sh <name> <scene> <seed> <tick>: what the picture of this tick of a random run does
S=/tmp/claude-0/s/686048721286/scratchpad; cd $S; q="20 load 2;"; [ $2 != 2 ] && [ $2 != 0 ] && q="${q}460 scene $2;"; T=900 L=0 ./prof.sh hx_$1_$4 $4 $(($4+1)) $S/sv_A "${q}700 hands $3" > v2/64/hx_$1_$4.sum 2>&1; echo "== $1 $4: $(cut -c1-120 v2/64/hx_$1_$4.sum)"; python3 -I a9/sum.py a9/r/hx_$1_$4.tsv 40 | grep -A16 "own time" | cut -c1-110
