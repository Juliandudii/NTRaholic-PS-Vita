#!/bin/bash
# run.sh <run name> <ticks> <save folder> "<SIM_BOT>" : the recorder copy of the simulated console (env SIM_MEM, SIM_MEM2)
S=/tmp/claude-0/s/686048721286/scratchpad; d=$(mktemp -d $S/v2/70/mem/r_$1.XXXXXX); mkdir -p $d/ux0/data/ntraholic $d/ur0/data $d/app0/tailor $d/app0/sce_sys; P=/home/user/ntraholic-vita-port/port
ln -s $P/fonts $d/app0/fonts; ln -s $P/tailor/* $d/app0/tailor/; ln -s $P/vita/sce_sys/pic0.png $d/app0/tailor/boot.png; ln -s $P/vita/sce_sys/trophy $d/app0/sce_sys/trophy; for f in $S/vdata/*; do ln -s "$f" $d/ux0/data/ntraholic/; done; touch $d/ur0/data/libshacccg.suprx; cp -r $3 $d/ux0/data/ntraholic/save; : > $d/in.txt
SIM_BOT="$4" SIM_FAST=1 SIM_ROOT=$d SIM_INPUT=$d/in.txt SIM_TICKS=$2 timeout ${T:-100} qemu-arm -cpu cortex-a9 ${PROG:-$S/v2/70/mem/ntraholic} > $d/log 2>&1; echo "$1: exit $?, refused $(grep -c REFUSED $d/log)"; cp $d/log $S/v2/70/mem/$1.log
