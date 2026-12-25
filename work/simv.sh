#!/bin/bash
# links the console program's own object files with the stand-ins into $S/simv/ntraholic
S=/tmp/claude-0/s/686048721286/scratchpad; export PATH=/usr/local/vitasdk/bin:$PATH; mkdir -p $S/simv/o
P=/home/user/ntraholic-vita-port/port
F="-mthumb -mcpu=cortex-a9 -mfpu=neon -mfloat-abi=hard"
arm-vita-eabi-gcc -c -O1 -g1 $F -fno-builtin -fno-tree-loop-distribute-patterns -w -o $S/simv/o/sim.o /home/user/ntraholic-vita-port/port/sim/sim.c 2>&1 | grep -E "error|Error" -A3 | head -30
for f in host/bot sim/simbot; do arm-vita-eabi-g++ -c -std=gnu++20 -O1 -g1 $F -fno-strict-aliasing -fwrapv -w -I$P/runtime -I$P/engine -I$S/gen/cpp $([ $f = host/bot ] && echo -Dpad_mouse=sim_mouse -Dpad_mouse_button=sim_button) -o $S/simv/o/$(basename $f).o $P/$f.cpp 2>&1 | grep -E "error|Error" | head; done
cd $S/vbuild && arm-vita-eabi-g++ $F -Wl,--gc-sections -Wl,-e,sim_start -Wl,-u,sim_start -o $S/simv/ntraholic $S/simv/o/sim.o $S/simv/o/bot.o $S/simv/o/simbot.o $(find CMakeFiles/ntraholic.dir -name "*.obj" | sort) -lmathneon -lvorbisfile -lvorbis -logg -lfreetype -lpng -lbz2 -lz -lm 2>&1 | grep -E "error|undefined|multiple" | cut -c1-250 | sort -u | head -20
arm-vita-eabi-readelf -SW $S/simv/ntraholic | grep -o "vitalink[^ ]*" | sort -u | tr '\n' ' '
