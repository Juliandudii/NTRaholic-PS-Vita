#!/bin/bash
# simgstory.sh story|replay <scene> <name>...: plays stories one after the other on the simulated console with the real vitaGL
S=/tmp/claude-0/s/686048721286/scratchpad; k=$1; sc=$2; shift 2; sv=A; [ $k = replay ] && sv=B; printf "60 tap 960 865\n160 tap 1090 573\n" > $S/simv/load.txt
for n in "$@"; do (export SIM_BOT="410 quit x;480 speed 6;500 $k $n" R=s-$k-$sc-$n T=${T:-150}; [ $sc != 2 ] && export SIM_SCENE="420 $sc"; $S/simg_run.sh $S/simv/load.txt ${FR:-15000} $S/sv_$sv); f=$S/simg/s-$k-$sc-$n/log; echo "$k $n: $(grep "\[bot\] story" $f | cut -c1-110); refusals $(grep -c REFUSED $f); $(tail -30 $f | grep "exit code\|ended itself" | cut -c1-60)"; rm -rf $S/simg/s-$k-$sc-$n/ux0; done
