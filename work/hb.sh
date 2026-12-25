#!/bin/bash
# builds a Linux test program (rt_test or ntraholic); prints only problems
S=/tmp/claude-0/s/686048721286/scratchpad; cd /home/user/ntraholic-vita-port/port/host && make -j4 GEN=$S/gen/cpp OUT=$S/build $S/build/$1 2>&1 | grep -E "error|Error|undefined|warning: unused" | cut -c1-${2:-260} | sort -u | head -${3:-30}
