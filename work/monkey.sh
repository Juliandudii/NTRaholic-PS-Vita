#!/bin/bash
# random clicking in parallel: monkey.sh <scene> <frames> <seed> <seed> ...
S=/tmp/claude-0/s/686048721286/scratchpad; cd /home/user/ntraholic-vita-port/port; sc=$1; fr=$2; shift 2; mkdir -p $S/mk; for k in "$@"; do ( printf "5 scene $sc\n30 bot speed ${SP:-12}\n31 bot monkey $k\n" > $S/mk/$sc-$k.txt; rm -rf $S/mk/$sc-$k.save; [ -n "$FROM" ] && cp -r $FROM $S/mk/$sc-$k.save; GAME_FAST=1 BOT_LOG=1 timeout ${T:-75} $S/build/ntraholic $S/vdata --shots $S/shots --save $S/mk/$sc-$k.save --scene 0 --frames $fr --script $S/mk/$sc-$k.txt > $S/mk/$sc-$k.log 2>&1; echo "exit code $?" >> $S/mk/$sc-$k.log ) & done; wait
for k in "$@"; do f=$S/mk/$sc-$k.log; echo "seed $k: $(grep -c "" $f) lines; $(grep "clicks on" $f | cut -c1-90) $(tail -1 $f)"; done
cat $(for k in "$@"; do echo $S/mk/$sc-$k.log; done) | grep "^\[exception\]\|^\[missing\]\|cannot add\|not part of" | sort | uniq -c | sort -rn | head -${N:-40} | cut -c1-200
