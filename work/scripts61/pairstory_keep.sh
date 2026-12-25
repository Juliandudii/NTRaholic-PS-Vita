#!/bin/bash
# pairstory.sh "<scene> <kind> <name>" "<ticks>": the same story on the PC and on the simulated console with the real vitaGL; compares pictures by numbers and deletes them
S=/tmp/claude-0/s/686048721286/scratchpad; set -- $1 "$2" ${@:3}; sc=$1; k=$2; n=$3; t="$4"; last=0; for x in $t; do [ $x -gt $last ] && last=$x; done; sv=A; [ $k = replay ] && sv=B
printf "60 tap 960 865\n160 tap 1090 573\n" > $S/v2/63/load.txt; [ $sc != 2 ] && export SIM_SCENE="420 $sc"; export SIM_BOT="480 speed ${SPEED:-20};500 $k $n" PCBOT="480 bot speed ${SPEED:-20};500 bot $k $n" T=${T:-400}; $S/pair.sh st_$n $S/sv_$sv $S/v2/63/load.txt $((last + 5)) "$t"; 
