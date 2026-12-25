#!/bin/bash
# compiles the generated code and the runtime for the Vita; objects land in armobj
S=/tmp/claude-0/s/686048721286/scratchpad; export VITASDK=/usr/local/vitasdk PATH=/usr/local/vitasdk/bin:$PATH; mkdir -p $S/armobj; cd $S/gen/cpp
ls *.cpp | xargs -P 3 -I{} sh -c 'o='$S'/armobj/$(basename {} .cpp).o; [ $o -nt {} ] || ccache arm-vita-eabi-g++ -std=gnu++20 -Os -mthumb -mcpu=cortex-a9 -mfpu=neon -mfloat-abi=hard -ffunction-sections -fdata-sections -fno-strict-aliasing -fwrapv -w -I/home/user/ntraholic-vita-port/port/runtime -c {} -o $o 2>&1 | grep -E "error" | head -5'
for f in gc core fmt bcl; do arm-vita-eabi-g++ -std=gnu++20 -Os -mthumb -mcpu=cortex-a9 -mfpu=neon -mfloat-abi=hard -ffunction-sections -fdata-sections -fno-strict-aliasing -fwrapv -w -I/home/user/ntraholic-vita-port/port/runtime -I$S/gen/cpp -c /home/user/ntraholic-vita-port/port/runtime/$f.cpp -o $S/armobj/rt_$f.o 2>&1 | grep -E "error" | cut -c1-300 | head -8; done
arm-vita-eabi-size -t $S/armobj/*.o | tail -1; echo done
