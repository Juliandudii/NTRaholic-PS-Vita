#!/bin/bash
# simq.sh <run prefix> <save folder> <scripts...>: test scripts on the simulated console, up to 4 at a time; prints what it refused and each run's last lines
S=/tmp/claude-0/s/686048721286/scratchpad; export S PRE=$1 SV_=$2; shift 2; cd $S
one() { f=$1; n=$(basename $f .txt); t=$(python3 -I scripts61/simscript.py $f | sed -n 1p | cut -d" " -f1); B="$(python3 -I scripts61/simscript.py $f | sed -n 2p)"; SIM_BOT="$B" SIM_TROPHIES=${SIM_TROPHIES:-0} R=$PRE$n T=${T:-280} bash simg_run.sh v2/67/tr/none.txt ${TICKS:-$t} $SV_ > simg/$PRE$n.out 2>&1; L=simg/$PRE$n/log; echo "$n: exit $? ticks ${TICKS:-$t}, refused $(grep -c REFUSED $L), errors $(grep -c 'xception\|ABORT\|egmentation' $L), $(grep -o 'graphics memory.*' $L | tail -1 | cut -c1-120)"; }; export -f one
printf '%s\n' "$@" | xargs -P ${PAR:-4} -I{} bash -c 'one {}'
