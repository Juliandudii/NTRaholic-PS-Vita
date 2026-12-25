#!/bin/bash
# strides.sh <options>: the published Vita measurement on the model (at 500 MHz: mem=124 is the 110 of 444 MHz)
S=/tmp/claude-0/s/686048721286/scratchpad; cd $S/a9/st; declare -A V=([4]=16.6 [8]=29.6 [16]=35.0 [32]=47.4 [64]=47.4 [128]=47.6 [256]=48.0 [512]=49.4 [-2048]=33.8)
for s in 4 8 16 32 64 128 256 512 -2048 -16384; do QEMU_CPU=cortex-a9 $S/tools/qemu-arm-plug -plugin $S/a9/a9.so,sym=st.sym,out=st$s.tsv,from=1,to=2,warm=1$1 ./st.elf $s; grep ^F st$s.tsv | awk -v s=$s -v v="${V[$s]:-not published}" '{printf "  step %6s: model %.1f cycles a load, Vita %s\n", s, $3/40000, v}'; done
