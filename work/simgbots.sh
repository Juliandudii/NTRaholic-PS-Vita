#!/bin/bash
# simgbots.sh <ticks> <save:seed>...: random clicking (as touches) on the simulated console with the real vitaGL
S=/tmp/claude-0/s/686048721286/scratchpad; t=$1; shift; printf "60 tap 960 865\n160 tap 1090 573\n" > $S/simv/load.txt
for a in "$@"; do s=${a%%:*}; k=${a##*:}; (SIM_SEED=$k SIM_BOT="500 speed ${SP:-12};501 monkey $k" R=g$s-$k T=${T:-570} $S/simg_run.sh $S/simv/load.txt $t $S/sv_$s; f=$S/simg/g$s-$k/log; echo "$s:$k $(grep "clicks on" $f | cut -c1-90); scenes $(grep -c "^scene" $f); refusals $(grep -c REFUSED $f); $(tail -40 $f | grep 'frames,\|ended itself\|exit code' | cut -c1-120 | tr '\n' ' ')") & done; wait
