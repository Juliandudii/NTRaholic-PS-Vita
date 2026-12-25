#!/bin/bash
# pcpixall.sh < list of "scene kind name": counts the graphics chip's work in every picture of whole stories, each in the place where the game shows it
S=/tmp/claude-0/s/686048721286/scratchpad; one() { sc=$1 k=$2 n=$3; go=""; [ $sc != 2 ] && go="300 scene $sc;"; T=600 $S/scripts61/pcpix.sh ${k}_${n}_$sc 0 ${FR:-9000} $S/sv_A "20 load 2;${go}450 speed ${STEP:-20};460 $k $n"; }
export -f one; export S FR STEP; xargs -P ${PAR:-4} -L1 bash -c 'one "$1" "$2" "$3"' _
