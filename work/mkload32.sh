#!/bin/bash
# random clicking from crafted saves: mkload.sh <frames> <save:seed> ...
S=/tmp/claude-0/s/686048721286/scratchpad; cd /home/user/ntraholic-vita-port/port; fr=$1; shift; mkdir -p $S/mk; for a in "$@"; do v=${a%:*}; k=${a#*:}; ( printf "60 click 960 865\n160 click 1090 573\n500 bot speed ${SP:-12}\n501 bot monkey $k\n" > $S/mk/M$v-$k.txt; rm -rf $S/mk/M$v-$k.save; cp -r $S/sv_$v $S/mk/M$v-$k.save; GAME_FAST=1 BOT_LOG=1 timeout ${T:-75} $S/build32/ntraholic $S/vdata --shots $S/shots --save $S/mk/M$v-$k.save --scene 0 --frames $fr --script $S/mk/M$v-$k.txt > $S/mk/M$v-$k.log 2>&1; echo "exit code $?" >> $S/mk/M$v-$k.log ) & done; wait
for a in "$@"; do f=$S/mk/M${a%:*}-${a#*:}.log; echo "$a: $(grep "clicks on" $f | cut -c1-60) | $(grep "test. memory" $f | cut -c8-) | $(tail -1 $f)"; done
cat $(for a in "$@"; do echo $S/mk/M${a%:*}-${a#*:}.log; done) | grep "^\[exception\]\|^\[missing\]\|cannot add\|not part of" | sort | uniq -c | sort -rn | head -${N:-40} | cut -c1-200
