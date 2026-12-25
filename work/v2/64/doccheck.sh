#!/bin/bash
# every command of BUILDING.md in the unpacked delivery, after build.sh
S=/tmp/claude-0/s/686048721286/scratchpad; R=$S/v2/64/deliv/ntraholic-vita-port; cd $R; export VITASDK=/usr/local/vitasdk; L=$S/v2/64/doccheck; mkdir -p $L
while ! grep -q "^exit" $S/v2/64/cleanbuild.log; do sleep 5; done
say() { echo "$1 $(date +%H:%M)"; }
nice -n 10 port/sim/build.sh port/build > $L/sim.log 2>&1; say "sim/build.sh exit $?"
printf '60 tap 960 540\n' > $L/in0.txt; sed -n 1,12p port/sim/input.py > $L/input_help.txt
nice -n 10 port/sim/run.sh port/build $S/vnew $L/in0.txt 300 $L/run_$$ > $L/run.log 2>&1; say "sim/run.sh exit $?"
nice -n 10 port/sim/timing/build.sh $S/v2/62/q/qemu-8.2.2 $L/tools_$$ > $L/tools.log 2>&1; say "sim/timing/build.sh exit $?"
LINES_OF_FUNCTIONS=5 nice -n 10 port/sim/timing/time.sh $L/tools_$$ port/build $S/vnew $L/time_$$ 500 560 "20 load 2" $S/sv_A > $L/time.log 2>&1; say "sim/timing/time.sh exit $?"
(cd port/host && nice -n 10 make -j2 GEN=../build/gen/cpp OUT=../build/host > $L/host.log 2>&1); say "make exit $?"
printf '20 load 2\n400 where\n500 shot home\n' > $L/list.txt; mkdir -p $L/save_$$ $L/shots; cp $S/sv_A/* $L/save_$$/; (cd port/host && PLAIN=1 GAME_FAST=1 ../build/host/ntraholic $S/vnew --save $L/save_$$ --scene 0 --frames 520 --script $L/list.txt --shots $L/shots > $L/hostrun.log 2>&1); say "Linux build runs, exit $?"
echo "done $(date +%H:%M)"
