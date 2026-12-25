#!/bin/bash
# runs the Linux build: run.sh <arguments>; prints the log without the repeated lines
S=/tmp/claude-0/s/686048721286/scratchpad; cd /home/user/ntraholic-vita-port/port
timeout ${T:-60} $S/build/ntraholic ${DATA:-$S/vdata} --shots $S/shots --save ${SAVE:-$S/save} "$@" 2>&1 | cut -c1-${W:-260} | head -${N:-120}
