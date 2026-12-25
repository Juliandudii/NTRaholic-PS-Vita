#!/bin/bash
# sg.sh <run name> <ticks> <save folder or -> "<commands for SIM_BOT>": the console's program on the simulated console, new menus; SHOT="ticks"
S=/tmp/claude-0/s/686048721286/scratchpad; : > $S/simg/none.txt; sv=$3; [ "$sv" = - ] && sv=; SIM_BOT="$4" R=$1 $S/simg_run.sh $S/simg/none.txt $2 $sv
