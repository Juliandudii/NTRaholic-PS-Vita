#!/bin/bash
# pix.sh <run> <from> <to> <save folder or -> "<commands for SIM_BOT>": counts what the graphics chip has to do in every picture; one line with the averages and the heaviest picture
S=/tmp/claude-0/s/686048721286/scratchpad; SIM_PIX=1 PROG=${PBIN:-$S/simgp}/ntraholic $S/sg.sh "x_$1" $3 $4 "$5"; python3 -I $S/scripts/pixsum.py $S/simg/x_$1/pixels.txt $(($3 - $2)) $1; cp $S/simg/x_$1/pixels.txt $S/v2/60/px/$1.txt; rm -rf $S/simg/x_$1
