#!/bin/bash
# 32-bit x86 build without graphics, static, with the console's optimisation: for counting instructions with valgrind
S=/tmp/claude-0/s/686048721286/scratchpad; cd /home/user/ntraholic-vita-port/port/host && make -j${J:-4} GEN=$S/gen/cpp OUT=$S/buildcg NOGL=1 CXX="ccache g++-13" LINK="g++-13 -m32 -static" OPT="-O2 -fno-gcse -m32 -msse2 -mfpmath=sse -funsigned-char -malign-double -DPROF" YLIBS="-lpng16 -lbz2 -lbrotlidec -lbrotlicommon" ZLIBS="-lm" $S/buildcg/ntraholic 2>&1 | grep -E "error|Error|undefined|cannot find" | cut -c1-260 | sort -u | head -30
