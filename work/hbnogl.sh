#!/bin/bash
# the test program without a graphics driver (host/nogl.cpp): everything runs, nothing is painted, so every picture can be gone through quickly
S=/tmp/claude-0/s/686048721286/scratchpad; cd /home/user/ntraholic-vita-port/port/host && make -j4 GEN=$S/gen/cpp OUT=$S/build_nogl NOGL=1 $S/build_nogl/ntraholic 2>&1 | grep -E "error|Error|undefined|cannot" | cut -c1-240 | sort -u | head -20
