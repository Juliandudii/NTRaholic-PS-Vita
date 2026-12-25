#!/bin/bash
# ride.sh <program> <tag> <late miss dash seed rides> ...: riders one after the other, four at once; prints their rides' lines into v2/69/rd/<tag>_<n>.log
S=/tmp/claude-0/s/686048721286/scratchpad; B=$1; tag=$2; shift 2; k=0; cd $S
one() { local n=$1; shift; local d=$S/v2/69/rd/$n; mkdir -p $d; cp -r $S/sv_A $d/sv 2>/dev/null; printf '20 load 2\n450 rider %s\n900000 quit\n' "$*" > $d/t.txt; (cd /home/user/ntraholic-vita-port/port; SKY=${SKY:-0} PLAIN=1 GAME_FAST=1 CLOCK=1766430000 OPTS=morning_report=0,hint_messages=0 LIBGL_ALWAYS_SOFTWARE=1 EGL_PLATFORM=surfaceless timeout ${T:-110} $B $S/vdata --shots $d --save $d/sv --scene 0 --frames 900000 --script $d/t.txt > $d/log 2>&1); grep "\[rider\]" $d/log > $S/v2/69/rd/$n.txt; echo "$n: $(wc -l < $S/v2/69/rd/$n.txt) rides"; }
for a in "$@"; do k=$((k+1)); one ${tag}_$k $a & done; wait
