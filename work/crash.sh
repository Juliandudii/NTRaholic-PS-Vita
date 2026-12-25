#!/bin/bash
# crash.sh <run folder in simg> <save folder> <ticks> "<commands>": where the simulated console's program stops
S=/tmp/claude-0/s/686048721286/scratchpad; cd $S; export PATH=/usr/local/vitasdk/bin:$PATH; d=$S/simg/$1; rm -rf $d/ux0/data/ntraholic/save; cp -r $2 $d/ux0/data/ntraholic/save; pt=$((20000 + RANDOM % 20000)); (SIM_BOT="$4" SIM_FAST=1 SIM_ROOT=$d SIM_INPUT=$d/in.txt SIM_TICKS=$3 QEMU_CPU=cortex-a9 timeout 300 qemu-arm -g $pt simg/ntraholic > $d/log2 2>&1 &); sleep 1
timeout 280 arm-vita-eabi-gdb -q -batch -ex "file simg/ntraholic" -ex "target remote :$pt" -ex continue -ex "bt 16" -ex "x/2i \$pc" -ex "info registers r0 r1 r2 r3" 2>&1 | grep -v "New Thread\|^$\|Switching" | tail -26 | cut -c1-260
