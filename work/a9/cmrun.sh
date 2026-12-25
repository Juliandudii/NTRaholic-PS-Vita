#!/bin/bash
# cmrun.sh <model options>: CoreMark per MHz on the model
S=/tmp/claude-0/s/686048721286/scratchpad; cd $S/a9/cm; o=$(mktemp); QEMU_CPU=cortex-a9 $S/tools/qemu-arm-plug -plugin $S/a9/a9.so,sym=cm.sym,out=$o,from=1,to=2,warm=1$1 ./cm.elf 0 0 0x66 30 > /dev/null 2>&1; python3 -I -c "
import sys
f=[l for l in open('$o') if l[0]=='F'][0].split('\t'); c,i=float(f[2]),float(f[3]); print('$1','CoreMark/MHz %.2f  instructions per cycle %.2f  wrong branches %.1f %% of %d  L1 misses %s %s'%(30e6/c, i/c, 100*float(f[7])/float(f[8]), int(f[8]), f[4], f[5]))"; rm -f $o
