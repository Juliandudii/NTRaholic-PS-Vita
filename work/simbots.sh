#!/bin/bash
# simbots.sh <ticks> <save:seed> ...: random clicking on the simulated console, four at a time
S=/tmp/claude-0/s/686048721286/scratchpad; n=$1; shift; printf "60 tap 960 865\n160 tap 1090 573\n" > $S/simv/load.txt; for a in "$@"; do v=${a%:*}; k=${a#*:}; (R=b$v-$k SIM_BOT="500 speed ${SP:-12};501 monkey $k" $S/sim.sh $S/simv/load.txt $n $S/sv_$v) & done; wait
for a in "$@"; do f=$S/simv/b${a%:*}-${a#*:}/log; echo "$a: $(grep "clicks on" $f | cut -c1-90) $(grep "exit code\|REFUSED" $f | sort | uniq -c | head -3)"; done; cat $(for a in "$@"; do echo $S/simv/b${a%:*}-${a#*:}/log; done) | grep "^\[exception\]\|^\[missing\]\|cannot add\|not part of" | sort | uniq -c | sort -rn | head -${N:-20} | cut -c1-200
