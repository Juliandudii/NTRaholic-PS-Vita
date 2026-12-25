#!/bin/bash
# simemu.sh: my folders laid out as sim/emu.sh expects them, then builds $S/emub/sim/emu.bin
S=/tmp/claude-0/s/686048721286/scratchpad; mkdir -p $S/emub/sim; ln -sfn $S/vbuild $S/emub/vita; ln -sfn $S/gen $S/emub/gen; cp $S/simg/shaders_cpu.inc $S/simv/o/bot.o $S/simv/o/simbot.o $S/emub/sim/
export VITASDK=/usr/local/vitasdk; bash /home/user/ntraholic-vita-port/port/sim/emu.sh $S/emub
