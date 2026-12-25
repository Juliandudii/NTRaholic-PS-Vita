#!/bin/bash
# compiles the engine for the Vita (syntax and types only matter here); prints errors
S=/tmp/claude-0/s/686048721286/scratchpad; P=/home/user/ntraholic-vita-port/port; export VITASDK=/usr/local/vitasdk PATH=/usr/local/vitasdk/bin:$PATH; mkdir -p $S/armobj/e; cd $P/engine
ls ${@:-*.cpp} | xargs -P 4 -I{} sh -c 'arm-vita-eabi-g++ -std=gnu++20 -O2 -mthumb -mcpu=cortex-a9 -mfpu=neon -mfloat-abi=hard -ffunction-sections -fdata-sections -fno-strict-aliasing -fwrapv -w -I/usr/local/vitasdk/arm-vita-eabi/include/freetype2 -I../runtime -I. -I'$S'/gen/cpp -c {} -o '$S'/armobj/e/{}.o 2>&1 | grep -E "error|fatal" | cut -c1-260 | head -8'
arm-vita-eabi-size -t $S/armobj/e/*.o | tail -1
