#!/bin/bash
# simall.sh: console objects + stand-ins + real vitaGL, and the list of functions for the timing model
S=/tmp/claude-0/s/686048721286/scratchpad; cd $S; bash simv.sh 2>&1 | grep -v "^vitalink" | cut -c1-300 | head -20; bash simg.sh 2>&1 | cut -c1-300 | head -20; python3 -I a9/sym.py /usr/local/vitasdk/bin/arm-vita-eabi-nm simg/ntraholic simg/ntraholic.sym simg/o/sim.o simg/o/simgxm.o simv/o/bot.o simv/o/simbot.o
