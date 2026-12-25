#!/bin/bash
# tryvar.sh <name> <python file that edits fast.h/moc3.cpp/render.cpp in the current folder> [cpp files]: builds a variant of the simulated console program as simg/nt_<name>
S=/tmp/claude-0/s/686048721286/scratchpad; P=/home/user/ntraholic-vita-port/port; n=$1; d=$S/v2/64/var_$n; mkdir -p $d; for f in ${3:-moc3.cpp}; do cp $P/engine/$f $d/; done; cp $P/engine/fast.h $d/; (cd $d && python3 -I $2) || exit 1
bash $S/scripts61/simvar.sh $d $S/simg/nt_$n; cd $S; python3 -I a9/sym.py /usr/local/vitasdk/bin/arm-vita-eabi-nm simg/nt_$n simg/nt_$n.sym simg/o/sim.o simg/o/simgxm.o simv/o/bot.o simv/o/simbot.o > /dev/null; ls simg/nt_$n
