#!/bin/bash
# hid.sh "<scene> <kind> <name> <tick>": how many layers the chip shades in one picture, and how many of them are not hidden behind something opaque (numbers only, the picture itself is thrown away)
S=/tmp/claude-0/s/686048721286/scratchpad; set -- $1; go=""; [ $1 != 2 ] && go="300 scene $1;"; SIM_PIX=1 PROG=$S/simgp/ntraholic SHOT="$4" T=900 $S/sg.sh "y_$3" $(($4 + 3)) $S/sv_A "20 load 2;${go}450 speed 20;460 $2 $3"
echo "$3 $4: $(grep "layers of a target" $S/simg/y_$3/log | sed 's/.*layers of a target with/target/' | tr '\n' ';')"; rm -rf $S/simg/y_$3
