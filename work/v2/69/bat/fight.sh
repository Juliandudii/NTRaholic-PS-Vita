#!/bin/bash
# fight.sh <tag> "<late miss seed battles level>" ...: up to four fighting robots at once; env FIXES_OFF=1: the original's rules
S=/tmp/claude-0/s/686048721286/scratchpad; B=$S/v2/69/bat; tag=$1; shift; k=0
for a in "$@"; do k=$((k+1)); d=$(mktemp -d $B/run.XXXXXX); cp -r $S/sv_A $d/sv; printf '20 load 2\n440 more seed 12345\n450 fighter %s\n%s quit\n' "$a" "${LAST:-200000}" > $d/s.txt
 (cd /home/user/ntraholic-vita-port/port; PLAIN=1 GAME_FAST=1 GAME_SEED=$k NOGL=1 CLOCK=1766430000 OPTS=morning_report=0,hint_messages=0 timeout ${T:-100} ${BIN:-$S/build/ntraholic} $S/vdata --shots $d --save $d/sv --scene 0 --frames $((${LAST:-200000}+10)) --script $d/s.txt > $d/log 2>&1; echo "exit $?" >> $d/log; grep "^\[fighter\]\|^exit" $d/log > $B/${tag}_$k.txt; echo $d >> $B/${tag}_$k.txt) & done; wait
