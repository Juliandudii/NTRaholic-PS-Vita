#!/bin/bash
# builds the console program and the VPK into $S/vbuild; prints only problems
S=/tmp/claude-0/s/686048721286/scratchpad; export VITASDK=/usr/local/vitasdk PATH=/usr/local/vitasdk/bin:$PATH; mkdir -p $S/vbuild && cd $S/vbuild && { [ -f build.ninja ] || cmake -G Ninja -DGEN=$S/gen/cpp /home/user/ntraholic-vita-port/port/vita 2>&1 | grep -iE "error|warning" -A5; true; } && ninja -j4 2>&1 | grep -E "error|Error|undefined|FAILED|warning: " | cut -c1-${1:-300} | sort -u | head -${2:-30}
